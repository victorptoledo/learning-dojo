package feed

import (
	"cmp"
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"
	"slices"
	"strconv"
	"time"
)

// feedPage is one page of the feed; NextCursor is nil on the last page.
type feedPage struct {
	Data       []Event `json:"data"`
	NextCursor *string `json:"nextCursor"`
}

// position is the place of an event in the feed.
type position struct {
	occurredAt time.Time
	id         int64
}

func positionOf(event Event) position { return position{event.OccurredAt, event.ID} }

func newestFirst(a, b position) int {
	return cmp.Or(b.occurredAt.Compare(a.occurredAt), cmp.Compare(b.id, a.id))
}

// NewHandler serves GET /events, newest first, paged with an opaque keyset cursor.
func NewHandler(store *Store) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /events", func(w http.ResponseWriter, r *http.Request) {
		page, err := readPage(store, r.URL.Query())
		if err != nil {
			writeError(w, r, err)
			return
		}
		if page.NextCursor != nil {
			query := r.URL.Query()
			query.Set("cursor", *page.NextCursor)
			w.Header().Set("Link", fmt.Sprintf(`<http://%s%s?%s>; rel="next"`, r.Host, r.URL.Path, query.Encode()))
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(page)
	})
	return mux
}

func readPage(store *Store, query url.Values) (feedPage, error) {
	limit, err := strconv.Atoi(cmp.Or(query.Get("limit"), "20"))
	if err != nil || limit < 1 || limit > 100 {
		return feedPage{}, ParameterError{"limit", "limit must be a whole number between 1 and 100"}
	}
	eventType := query.Get("type")
	events := slices.DeleteFunc(store.All(), func(event Event) bool {
		return eventType != "" && event.Type != eventType
	})
	if query.Has("cursor") {
		after, err := decodeCursor(query.Get("cursor"), eventType)
		if err != nil {
			return feedPage{}, err
		}
		events = slices.DeleteFunc(events, func(event Event) bool {
			return newestFirst(positionOf(event), after.position) <= 0
		})
	}
	slices.SortFunc(events, func(a, b Event) int { return newestFirst(positionOf(a), positionOf(b)) })
	if len(events) <= limit {
		return feedPage{Data: events}, nil
	}
	next := cursor{positionOf(events[limit-1]), eventType}.encode()
	return feedPage{events[:limit], &next}, nil
}
