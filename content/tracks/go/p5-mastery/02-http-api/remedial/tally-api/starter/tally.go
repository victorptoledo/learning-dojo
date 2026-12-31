// Package tally serves named counters over HTTP.
package tally

import (
	"encoding/json"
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
	panic("todo: write Add")
}

// Get returns the value of a counter and whether it exists.
func (t *Tallies) Get(name string) (int, bool) {
	panic("todo: write Get")
}

// Delete removes a counter and reports whether it existed.
func (t *Tallies) Delete(name string) bool {
	panic("todo: write Delete")
}

// Tally is a counter as JSON.
type Tally struct {
	Name  string `json:"name"`
	Value int    `json:"value"`
}

// NewHandler returns the API over tallies.
func NewHandler(tallies *Tallies) http.Handler {
	panic("todo: write NewHandler")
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
