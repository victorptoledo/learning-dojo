package tracker

import (
	"encoding/json"
	"errors"
	"log"
	"net/http"
)

// handler is a handler that may fail before it writes anything; the error becomes a problem detail.
type handler func(http.ResponseWriter, *http.Request) error

func (h handler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	err := h(w, r)
	if err == nil {
		return
	}
	problem, ok := errors.AsType[*Error](err)
	if !ok {
		log.Printf("unexpected error on %s: %v", r.URL.Path, err)
		problem = &Error{http.StatusInternalServerError, "an unexpected error occurred"}
	}
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(problem.Status)
	json.NewEncoder(w).Encode(map[string]any{
		"title": http.StatusText(problem.Status), "status": problem.Status, "detail": problem.Detail,
	})
}

// readJSON decodes the body into a T, or returns a 400.
func readJSON[T any](r *http.Request) (T, error) {
	var value T
	if err := json.NewDecoder(r.Body).Decode(&value); err != nil {
		return value, badRequest("the body is not the JSON of this request: %v", err)
	}
	return value, nil
}

// writeJSON answers with a status and a JSON body. Set other headers before calling it.
func writeJSON(w http.ResponseWriter, status int, body any) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(body)
}
