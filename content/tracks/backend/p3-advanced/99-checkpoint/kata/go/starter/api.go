package statements

import (
	"net/http"
)

// NewHandler is the HTTP side of the API.
func NewHandler(accounts *AccountService, slo *SloTracker) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /slo", func(w http.ResponseWriter, _ *http.Request) { respond(w, slo.Report(), nil) })
	// TODO: add the four endpoints.
	return measure(slo, mux)
}
