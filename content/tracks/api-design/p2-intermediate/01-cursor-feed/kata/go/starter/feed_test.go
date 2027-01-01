package feed_test

import (
	"testing"

	"dojo/feed"
)

func TestTheFirstPageHasTwentyEventsAndANextCursor(t *testing.T) {
	page := send(t, feed.NewHandler(feed.NewStore()), "GET", "/events", "").wantStatus(200)
	if data, _ := page.at("data").([]any); len(data) != 20 {
		t.Errorf("%d events, want 20", len(data))
	}
	if cursor, _ := page.at("nextCursor").(string); cursor == "" {
		t.Error("there is no next cursor")
	}
}

func TestAGarbageCursorIsA400(t *testing.T) {
	send(t, feed.NewHandler(feed.NewStore()), "GET", "/events?cursor=not+a+cursor", "").wantStatus(400)
}
