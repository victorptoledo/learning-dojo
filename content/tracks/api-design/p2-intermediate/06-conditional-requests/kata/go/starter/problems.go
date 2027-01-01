package documents

import (
	"encoding/json"
	"errors"
	"log"
	"net/http"
)

// writeError answers with a problem detail. Written for you.
func writeError(w http.ResponseWriter, r *http.Request, err error) {
	status, kind, title := http.StatusInternalServerError, "internal-error", "Internal Server Error"
	detail := err.Error()
	switch {
	case errors.Is(err, ErrNotFound):
		status, kind, title = http.StatusNotFound, "document-not-found", "Document not found"
	case errors.Is(err, ErrPreconditionRequired):
		status, kind, title = http.StatusPreconditionRequired, "precondition-required", "Precondition required"
	case errors.Is(err, ErrPreconditionFailed):
		status, kind, title = http.StatusPreconditionFailed, "precondition-failed", "Precondition failed"
	case errors.Is(err, ErrInvalid):
		status, kind, title = http.StatusBadRequest, "invalid-request", "Invalid request"
	default:
		log.Printf("unexpected error on %s: %v", r.URL.Path, err)
		detail = "an unexpected error occurred"
	}
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(map[string]any{
		"type": "https://api.dojo.example/problems/" + kind, "title": title, "status": status,
		"detail": detail, "instance": r.URL.Path,
	})
}
