package feed

import (
	"encoding/json"
	"errors"
	"log"
	"net/http"
)

const problemTypes = "https://api.dojo.example/problems/"

// writeError answers with a problem detail. Written for you.
func writeError(w http.ResponseWriter, r *http.Request, err error) {
	status := http.StatusBadRequest
	problem := map[string]any{"detail": err.Error(), "instance": r.URL.Path}
	if errors.Is(err, ErrInvalidCursor) {
		problem["type"], problem["title"] = problemTypes+"invalid-cursor", "Invalid cursor"
	} else if invalid, ok := errors.AsType[ParameterError](err); ok {
		problem["type"], problem["title"] = problemTypes+"invalid-parameter", "Invalid query parameter"
		problem["parameter"] = invalid.Parameter
	} else {
		log.Printf("unexpected error on %s: %v", r.URL.Path, err)
		status = http.StatusInternalServerError
		problem["type"], problem["title"] = "about:blank", http.StatusText(status)
		problem["detail"] = "an unexpected error occurred"
	}
	problem["status"] = status
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(problem)
}
