package feed

import (
	"cmp"
	"encoding/json"
	"net/http"
	"slices"
	"strconv"
)

// feedPage is one page of the feed; NextCursor is nil on the last page.
type feedPage struct {
	Data       []Event `json:"data"`
	NextCursor *string `json:"nextCursor"`
}

func newestFirst(a, b Event) int {
	return cmp.Or(b.OccurredAt.Compare(a.OccurredAt), cmp.Compare(b.ID, a.ID))
}

// NewHandler serves GET /events, newest first.
func NewHandler(store *Store) http.Handler {
	// TODO: replace the offset with an opaque cursor, and add the Link header.
	mux := http.NewServeMux()
	mux.HandleFunc("GET /events", func(w http.ResponseWriter, r *http.Request) {
		query := r.URL.Query()
		offset, _ := strconv.Atoi(query.Get("offset"))
		limit, err := strconv.Atoi(cmp.Or(query.Get("limit"), "20"))
		if err != nil {
			writeError(w, r, ParameterError{"limit", "limit must be a number"})
			return
		}
		events := slices.DeleteFunc(store.All(), func(event Event) bool {
			return query.Has("type") && event.Type != query.Get("type")
		})
		slices.SortFunc(events, newestFirst)
		page := feedPage{}
		start, end := min(offset, len(events)), min(offset+limit, len(events))
		page.Data = events[start:end]
		if end < len(events) {
			next := strconv.Itoa(end)
			page.NextCursor = &next
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(page)
	})
	return mux
}
