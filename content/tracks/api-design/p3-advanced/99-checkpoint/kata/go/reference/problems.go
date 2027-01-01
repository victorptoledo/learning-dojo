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

// problemError is an error that knows its whole answer. header is a name and its value, or empty.
type problemError struct {
	status              int
	kind, title, detail string
	header              [2]string
}

func (e problemError) Error() string { return e.detail }

// writeError answers with a problem detail (RFC 9457). The headers that are already set stay.
func writeError(w http.ResponseWriter, err error) {
	problem, ok := errors.AsType[problemError](err)
	switch {
	case ok:
		if problem.header[0] != "" {
			w.Header().Set(problem.header[0], problem.header[1])
		}
		writeProblem(w, problem.status, problem.kind, problem.title, problem.detail)
	case errors.Is(err, ErrInvalid):
		writeProblem(w, http.StatusBadRequest, "invalid-request", "Invalid request", err.Error())
	default:
		log.Printf("unexpected error: %v", err)
		writeProblem(w, http.StatusInternalServerError, "internal-error", "Internal Server Error", "an unexpected error occurred")
	}
}

func writeProblem(w http.ResponseWriter, status int, kind, title, detail string) {
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(map[string]any{
		"type": problemTypes + kind, "title": title, "status": status, "detail": detail,
	})
}
