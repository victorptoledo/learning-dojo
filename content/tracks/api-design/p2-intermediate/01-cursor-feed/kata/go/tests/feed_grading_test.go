package feed_test

import (
	"cmp"
	"net/http"
	"net/url"
	"slices"
	"strconv"
	"strings"
	"testing"

	"dojo/feed"
)

var eventTypes = []string{"order.created", "order.paid", "order.shipped"}

// seeded returns the seeded IDs newest first, computed from how NewStore seeds them.
func seeded(eventType string) []int {
	var ids []int
	for i := 1; i <= 50; i++ {
		if eventType == "" || eventTypes[i%3] == eventType {
			ids = append(ids, i)
		}
	}
	slices.SortFunc(ids, func(a, b int) int {
		return cmp.Or(cmp.Compare(b*7%50/2, a*7%50/2), cmp.Compare(b, a))
	})
	return ids
}

func ids(page answer) []int {
	page.t.Helper()
	data, ok := page.at("data").([]any)
	if !ok {
		page.t.Fatalf("data is not a list: %s", page.Body)
	}
	found := []int{}
	for i := range data {
		id, _ := page.at("data", i, "id").(float64)
		found = append(found, int(id))
	}
	return found
}

func next(page answer) string {
	page.t.Helper()
	cursor, _ := page.at("nextCursor").(string)
	return cursor
}

// walk returns every ID from the first page to the last.
func walk(t *testing.T, api http.Handler, query string, between func()) []int {
	t.Helper()
	page := send(t, api, "GET", "/events?"+query, "").wantStatus(200)
	seen := ids(page)
	between()
	for guard := 0; next(page) != "" && guard < 200; guard++ {
		page = send(t, api, "GET", "/events?"+query+"&cursor="+next(page), "").wantStatus(200)
		seen = append(seen, ids(page)...)
	}
	return seen
}

func newAPI() http.Handler { return feed.NewHandler(feed.NewStore()) }

func (a answer) wantProblem(kind string) answer {
	a.t.Helper()
	return a.wantStatus(400).
		wantHeader("Content-Type", "application/problem+json").
		want("https://api.dojo.example/problems/"+kind, "type")
}

func TestTheFeedIsNewestFirstByTimeThenID(t *testing.T) {
	if got := walk(t, newAPI(), "limit=100", func() {}); !slices.Equal(got, seeded("")) {
		t.Errorf("the feed is %v, want %v", got, seeded(""))
	}
}

func TestWalkingSmallPagesVisitsEveryEventOnceInOrder(t *testing.T) {
	want := seeded("order.paid")
	if got := walk(t, newAPI(), "type=order.paid&limit=3", func() {}); !slices.Equal(got, want) {
		t.Errorf("the walk gives %v, want %v", got, want)
	}
}

func TestEventsThatArriveBetweenTwoPagesNeitherRepeatNorHideOlderOnes(t *testing.T) {
	store := feed.NewStore()
	got := walk(t, feed.NewHandler(store), "limit=7", func() {
		store.Append("order.created", "order-9001")
		store.Append("order.paid", "order-9001")
		store.Append("order.created", "order-9002")
	})
	if !slices.Equal(got, seeded("")) {
		t.Errorf("the walk gives %v, want %v", got, seeded(""))
	}
}

func TestTheCursorIsOpaqueAndComesWithANextLink(t *testing.T) {
	first := send(t, newAPI(), "GET", "/events?type=order.shipped&limit=4", "").wantStatus(200)
	cursor := next(first)
	if _, err := strconv.Atoi(cursor); err == nil || cursor == "" || strings.Contains(cursor, "offset") {
		t.Errorf("the cursor %q is not opaque", cursor)
	}
	link := first.Header().Get("Link")
	for _, part := range []string{"<http", `rel="next"`, "cursor=" + cursor, "type=order.shipped", "limit=4"} {
		if !strings.Contains(link, part) {
			t.Errorf("the link %q does not have %q", link, part)
		}
	}
}

func TestTheLastPageHasANullCursorAndNoLink(t *testing.T) {
	last := send(t, newAPI(), "GET", "/events?type=order.shipped&limit=100", "").wantStatus(200)
	last.want(nil, "nextCursor").wantHeader("Link", "")
	if got, want := len(ids(last)), len(seeded("order.shipped")); got != want {
		t.Errorf("%d events, want %d", got, want)
	}
}

func TestAPageThatEndsExactlyAtTheLastEventIsTheLast(t *testing.T) {
	send(t, newAPI(), "GET", "/events?limit=50", "").wantStatus(200).want(nil, "nextCursor")
}

func TestACursorOnlyWorksWithTheFilterItWasIssuedFor(t *testing.T) {
	api := newAPI()
	cursor := next(send(t, api, "GET", "/events?type=order.paid&limit=2", "").wantStatus(200))
	send(t, api, "GET", "/events?type=order.shipped&cursor="+cursor, "").wantProblem("invalid-cursor")
	send(t, api, "GET", "/events?cursor="+cursor, "").wantProblem("invalid-cursor")
	send(t, api, "GET", "/events?type=order.paid&limit=2&cursor="+cursor, "").wantStatus(200)
}

func TestAGarbageOrTamperedCursorIsA400Problem(t *testing.T) {
	for _, cursor := range []string{"%%%", "aGVsbG8", "12", "djF8eHx5fHo"} {
		send(t, newAPI(), "GET", "/events?cursor="+url.QueryEscape(cursor), "").wantProblem("invalid-cursor")
	}
}

func TestTheLimitIsBetween1And100WithADefaultOf20(t *testing.T) {
	if got := len(ids(send(t, newAPI(), "GET", "/events", ""))); got != 20 {
		t.Errorf("%d events by default, want 20", got)
	}
	for _, limit := range []string{"0", "101"} {
		send(t, newAPI(), "GET", "/events?limit="+limit, "").
			wantProblem("invalid-parameter").want("limit", "parameter")
	}
}
