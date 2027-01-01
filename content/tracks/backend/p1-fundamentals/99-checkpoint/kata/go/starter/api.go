package tracker

import (
	"net/http"
)

// NewHandler serves the issue tracker.
func NewHandler(tracker *Tracker) http.Handler {
	// TODO: add the five endpoints of the README: mux.Handle("POST /projects", handler(...))
	return http.NewServeMux()
}
