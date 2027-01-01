package billing

import (
	"encoding/json"
	"errors"
	"net/http"
	"runtime/debug"
)

// ErrInvalid is a request that breaks the contract.
var ErrInvalid = errors.New("invalid request")

// writeError answers with a problem detail (RFC 9457).
func writeError(w http.ResponseWriter, r *http.Request, err error) {
	problem := map[string]any{"detail": err.Error()}
	status, kind, title := 0, "", ""
	switch {
	// Written for you, and correct: keep these two.
	case errors.Is(err, ErrUnauthorized):
		w.Header().Set("WWW-Authenticate", `Bearer error="invalid_token"`)
		status, kind, title = http.StatusUnauthorized, "unauthorized", "Unauthorized"
	case errors.Is(err, ErrInvalid):
		status, kind, title = http.StatusBadRequest, "invalid-request", "Invalid request"

	// So that support can debug from the screenshot (added during an incident).
	default:
		status, kind, title = http.StatusInternalServerError, "internal-error", "Internal Server Error"
		problem["trace"] = string(debug.Stack())
	}
	problem["type"] = "https://api.dojo.example/problems/" + kind
	problem["title"] = title
	problem["status"] = status
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(problem)
}
