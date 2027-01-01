package timeline_test

import (
	"fmt"
	"slices"
	"testing"
	"time"

	"dojo/timeline"
)

type world struct {
	*timeline.Service
	t     *testing.T
	clock *fakeClock
}

func newWorld(t *testing.T, threshold, inboxSize int) world {
	t.Helper()
	clock := newFakeClock()
	service, err := timeline.NewService(threshold, inboxSize, clock.now)
	if err != nil {
		t.Fatalf("NewService(%d, %d) failed: %v", threshold, inboxSize, err)
	}
	return world{service, t, clock}
}

func (w world) follow(followee string, followers ...string) {
	w.t.Helper()
	for _, follower := range followers {
		if err := w.Follow(follower, followee); err != nil {
			w.t.Fatalf("Follow(%q, %q) failed: %v", follower, followee, err)
		}
	}
}

func (w world) later(author string) timeline.Post {
	w.clock.advance(time.Second)
	return w.Post(author)
}

func (w world) wantTimeline(user string, limit int, want ...timeline.Post) {
	w.t.Helper()
	if got, err := w.Timeline(user, limit); err != nil || !slices.Equal(got, want) {
		w.t.Errorf("Timeline(%q, %d) = %v, %v; want %v", user, limit, got, err, want)
	}
}

func (w world) wantWrites(want int) {
	w.t.Helper()
	if got := w.InboxWrites(); got != want {
		w.t.Errorf("InboxWrites() = %d, want %d", got, want)
	}
}

func TestANormalPostIsPushedOncePerFollower(t *testing.T) {
	w := newWorld(t, 10, 100)
	w.follow("linus", "ada", "grace")
	post := w.later("linus")
	if want := (timeline.Post{ID: 1, Author: "linus", At: w.clock.now()}); post != want {
		t.Errorf("Post = %v, want %v", post, want)
	}
	w.wantWrites(2)
	w.wantTimeline("ada", 10, post)
	w.wantTimeline("grace", 10, post)
	w.wantTimeline("linus", 10) // your own posts are not in your home timeline
}

func TestACelebrityPostIsPulledNotPushed(t *testing.T) {
	w := newWorld(t, 3, 100)
	for i := range 500 {
		w.follow("star", fmt.Sprintf("fan%d", i))
	}
	post := w.later("star")
	w.wantWrites(0)
	w.wantTimeline("fan7", 10, post)
	w.wantTimeline("fan499", 10, post)
}

func TestPushedAndPulledPostsAreMergedNewestFirst(t *testing.T) {
	w := newWorld(t, 2, 100)
	w.follow("star", "ada", "bob")
	w.follow("linus", "ada")
	p1, p2, p3, p4 := w.later("linus"), w.later("star"), w.later("linus"), w.later("star")
	w.wantTimeline("ada", 10, p4, p3, p2, p1)
	w.wantTimeline("ada", 2, p4, p3)
	w.wantTimeline("ada", 0)
}

func TestPostsAtTheSameInstantAreOrderedByID(t *testing.T) {
	w := newWorld(t, 2, 100)
	w.follow("star", "ada", "bob")
	w.follow("linus", "ada")
	a, b, c := w.Post("linus"), w.Post("star"), w.Post("linus")
	w.wantTimeline("ada", 10, c, b, a)
}

func TestUnfollowingHidesPushedAndPulledPostsAtReadTime(t *testing.T) {
	w := newWorld(t, 2, 100)
	w.follow("star", "ada", "bob")
	w.follow("linus", "ada")
	pushed := w.later("linus")
	w.later("star")
	w.Unfollow("ada", "linus")
	w.Unfollow("ada", "star")
	w.wantTimeline("ada", 10)
	w.wantWrites(1)
	w.follow("linus", "ada")
	w.wantTimeline("ada", 10, pushed) // still in the inbox
}

func TestInboxesKeepOnlyTheNewestPosts(t *testing.T) {
	w := newWorld(t, 10, 3)
	w.follow("linus", "ada")
	w.later("linus")
	w.later("linus")
	c, d, e := w.later("linus"), w.later("linus"), w.later("linus")
	w.wantTimeline("ada", 10, e, d, c)
}

func TestAnAuthorCrossingTheThresholdAppearsOncePerPost(t *testing.T) {
	w := newWorld(t, 3, 100)
	w.follow("rising", "ada", "bob")
	before := w.later("rising")
	w.follow("rising", "cid")
	after := w.later("rising")
	w.wantWrites(2) // only the first post was pushed
	w.wantTimeline("ada", 10, after, before)
	w.wantTimeline("cid", 10, after)
	w.Unfollow("cid", "rising")
	w.Unfollow("bob", "rising")
	last := w.later("rising")
	w.wantTimeline("ada", 10, last, after, before)
}

func TestFollowingDoesNotBackfillPushedPostsButShowsPulledOnes(t *testing.T) {
	w := newWorld(t, 2, 100)
	w.follow("star", "x", "y")
	w.later("quiet")
	starPost := w.later("star")
	w.follow("quiet", "ada")
	w.follow("star", "ada")
	w.wantTimeline("ada", 10, starPost)
}

func TestReadingATimelineDoesNotDisturbThePulledPosts(t *testing.T) {
	w := newWorld(t, 1, 100)
	w.follow("star", "ada")
	var posts []timeline.Post
	for range 50 {
		posts = append(posts, w.later("star"))
	}
	for range 2 {
		w.wantTimeline("ada", 3, posts[49], posts[48], posts[47])
	}
}

func TestInvalidCallsAreRefused(t *testing.T) {
	if _, err := timeline.NewService(0, 10, time.Now); err == nil {
		t.Error("a threshold of 0 should be refused")
	}
	if _, err := timeline.NewService(10, 0, time.Now); err == nil {
		t.Error("an inbox size of 0 should be refused")
	}
	w := newWorld(t, 10, 10)
	if err := w.Follow("ada", "ada"); err == nil {
		t.Error("you cannot follow yourself")
	}
	if _, err := w.Timeline("ada", -1); err == nil {
		t.Error("a negative limit should be refused")
	}
	w.follow("linus", "ada", "ada")
	w.Unfollow("ada", "nobody")
	if w.Followers("linus") != 1 || w.Followers("nobody") != 0 {
		t.Errorf("followers: linus %d, nobody %d; want 1 and 0", w.Followers("linus"), w.Followers("nobody"))
	}
}
