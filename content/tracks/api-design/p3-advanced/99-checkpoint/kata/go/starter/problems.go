package exports

import (
	"encoding/json"
	"errors"
	"log"
	"net/http"
)

const problemTypes = "https://api.dojo.example/problems/"

// ErrInvalid is a request that breaks the contract.
var ErrInvalid = errors.New("invalid request")

// writeError answers with a problem detail (RFC 9457). Invalid requests already get theirs; add what
// the rules need.
func writeError(w http.ResponseWriter, err error) {
	if errors.Is(err, ErrInvalid) {
		writeProblem(w, http.StatusBadRequest, "invalid-request", "Invalid request", err.Error())
		return
	}
	log.Printf("unexpected error: %v", err)
	writeProblem(w, http.StatusInternalServerError, "internal-error", "Internal Server Error", "an unexpected error occurred")
}

func writeProblem(w http.ResponseWriter, status int, kind, title, detail string) {
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(map[string]any{
		"type": problemTypes + kind, "title": title, "status": status, "detail": detail,
	})
}
