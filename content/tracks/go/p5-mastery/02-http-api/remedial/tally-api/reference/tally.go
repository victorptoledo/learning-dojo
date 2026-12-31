// Package tally serves named counters over HTTP.
package tally

import (
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"sync"
)

// Tallies holds the counters. It is safe for concurrent use; its zero value is ready.
type Tallies struct {
	mu     sync.Mutex // guards values
	values map[string]int
}

// Add adds by to a counter and returns its new value.
func (t *Tallies) Add(name string, by int) int {
	t.mu.Lock()
	defer t.mu.Unlock()
	if t.values == nil {
		t.values = map[string]int{}
	}
	t.values[name] += by
	return t.values[name]
}

// Get returns the value of a counter and whether it exists.
func (t *Tallies) Get(name string) (int, bool) {
	t.mu.Lock()
	defer t.mu.Unlock()
	value, ok := t.values[name]
	return value, ok
}

// Delete removes a counter and reports whether it existed.
func (t *Tallies) Delete(name string) bool {
	t.mu.Lock()
	defer t.mu.Unlock()
	_, ok := t.values[name]
	delete(t.values, name)
	return ok
}

// Tally is a counter as JSON.
type Tally struct {
	Name  string `json:"name"`
	Value int    `json:"value"`
}

// NewHandler returns the API over tallies.
func NewHandler(tallies *Tallies) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /tallies/{name}", func(w http.ResponseWriter, r *http.Request) {
		name := r.PathValue("name")
		value, ok := tallies.Get(name)
		if !ok {
			writeError(w, http.StatusNotFound, "no such tally")
			return
		}
		writeJSON(w, http.StatusOK, Tally{name, value})
	})
	mux.HandleFunc("POST /tallies/{name}", func(w http.ResponseWriter, r *http.Request) {
		var body struct {
			By *int `json:"by"` // nil when it is missing
		}
		err := json.NewDecoder(r.Body).Decode(&body)
		if err != nil && !errors.Is(err, io.EOF) {
			writeError(w, http.StatusBadRequest, `the body must be {"by": number}`)
			return
		}
		by := 1
		if body.By != nil {
			by = *body.By
		}
		name := r.PathValue("name")
		writeJSON(w, http.StatusOK, Tally{name, tallies.Add(name, by)})
	})
	mux.HandleFunc("DELETE /tallies/{name}", func(w http.ResponseWriter, r *http.Request) {
		if !tallies.Delete(r.PathValue("name")) {
			writeError(w, http.StatusNotFound, "no such tally")
			return
		}
		w.WriteHeader(http.StatusNoContent)
	})
	return mux
}

// writeJSON answers with status and v as JSON.
func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

// writeError answers with status and {"error": message}.
func writeError(w http.ResponseWriter, status int, message string) {
	writeJSON(w, status, map[string]string{"error": message})
}
