package timeline_test

import (
	"testing"

	"dojo/timeline"
)

func TestAFollowerSeesANewPost(t *testing.T) {
	timelines, err := timeline.NewService(1000, 800, newFakeClock().now)
	if err != nil {
		t.Fatal(err)
	}
	if err := timelines.Follow("ada", "linus"); err != nil {
		t.Fatal(err)
	}
	post := timelines.Post("linus")
	posts, err := timelines.Timeline("ada", 20)
	if err != nil || len(posts) != 1 || posts[0] != post {
		t.Errorf("Timeline = %v, %v; want [%v]", posts, err, post)
	}
}
