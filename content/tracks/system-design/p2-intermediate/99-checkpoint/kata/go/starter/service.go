package timeline

import (
	"time"
)

// Service builds home timelines with hybrid fan-out: push for normal authors, pull for
// celebrities.
type Service struct{}

// NewService returns a service without users.
func NewService(celebrityThreshold, inboxSize int, now func() time.Time) (*Service, error) {
	panic("todo service")
}

// Follow is idempotent; nobody can follow themselves.
func (s *Service) Follow(follower, followee string) error {
	panic("todo follow")
}

// Unfollow is idempotent.
func (s *Service) Unfollow(follower, followee string) {
	panic("todo unfollow")
}

// Followers is the current number of followers.
func (s *Service) Followers(user string) int {
	panic("todo followers")
}

// Post pushes to follower inboxes, or keeps the post for pulling when the author is a celebrity.
func (s *Service) Post(author string) Post {
	panic("todo post")
}

// Timeline returns the newest posts of the accounts the user currently follows.
func (s *Service) Timeline(user string, limit int) ([]Post, error) {
	panic("todo timeline")
}

// InboxWrites counts the inbox insertions done by fan-out so far.
func (s *Service) InboxWrites() int {
	panic("todo inbox writes")
}
