package timeline

import (
	"cmp"
	"errors"
	"slices"
	"time"
)

// Service builds home timelines with hybrid fan-out: push for normal authors, pull for
// celebrities.
type Service struct {
	celebrityThreshold, inboxSize int
	now                           func() time.Time
	followers, following          map[string]map[string]bool
	inboxes, pulled               map[string][]Post
	lastID, inboxWrites           int
}

// NewService returns a service without users.
func NewService(celebrityThreshold, inboxSize int, now func() time.Time) (*Service, error) {
	if celebrityThreshold < 1 || inboxSize < 1 {
		return nil, errors.New("threshold and inbox size must be at least 1")
	}
	return &Service{
		celebrityThreshold: celebrityThreshold,
		inboxSize:          inboxSize,
		now:                now,
		followers:          map[string]map[string]bool{},
		following:          map[string]map[string]bool{},
		inboxes:            map[string][]Post{},
		pulled:             map[string][]Post{},
	}, nil
}

// Follow is idempotent; nobody can follow themselves.
func (s *Service) Follow(follower, followee string) error {
	if follower == followee {
		return errors.New("you cannot follow yourself")
	}
	link(s.followers, followee, follower)
	link(s.following, follower, followee)
	return nil
}

// Unfollow is idempotent.
func (s *Service) Unfollow(follower, followee string) {
	delete(s.followers[followee], follower)
	delete(s.following[follower], followee)
}

// Followers is the current number of followers.
func (s *Service) Followers(user string) int {
	return len(s.followers[user])
}

// Post pushes to follower inboxes, or keeps the post for pulling when the author is a celebrity.
func (s *Service) Post(author string) Post {
	s.lastID++
	post := Post{ID: s.lastID, Author: author, At: s.now()}
	if len(s.followers[author]) >= s.celebrityThreshold {
		s.pulled[author] = append(s.pulled[author], post)
		return post
	}
	for follower := range s.followers[author] {
		inbox := append(s.inboxes[follower], post)
		s.inboxes[follower] = inbox[max(0, len(inbox)-s.inboxSize):]
		s.inboxWrites++
	}
	return post
}

// Timeline returns the newest posts of the accounts the user currently follows.
func (s *Service) Timeline(user string, limit int) ([]Post, error) {
	if limit < 0 {
		return nil, errors.New("limit cannot be negative")
	}
	followees := s.following[user]
	var posts []Post
	for _, post := range s.inboxes[user] {
		if followees[post.Author] {
			posts = append(posts, post)
		}
	}
	for followee := range followees {
		pulled := s.pulled[followee]
		posts = append(posts, pulled[max(0, len(pulled)-limit):]...)
	}
	slices.SortFunc(posts, func(a, b Post) int {
		return cmp.Or(b.At.Compare(a.At), cmp.Compare(b.ID, a.ID))
	})
	return posts[:min(limit, len(posts))], nil
}

// InboxWrites counts the inbox insertions done by fan-out so far.
func (s *Service) InboxWrites() int {
	return s.inboxWrites
}

func link(links map[string]map[string]bool, from, to string) {
	if links[from] == nil {
		links[from] = map[string]bool{}
	}
	links[from][to] = true
}
