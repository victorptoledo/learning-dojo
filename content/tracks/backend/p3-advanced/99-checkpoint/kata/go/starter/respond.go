package statements

import (
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"strings"
	"time"
	"unicode/utf8"
)

// Error is an error with the status of its answer.
type Error struct {
	Status     int
	Message    string
	RetryAfter time.Duration
}

func (e *Error) Error() string { return e.Message }

// errAccountNotFound is the same whether the account does not exist or belongs to someone else.
var errAccountNotFound = &Error{Status: http.StatusNotFound, Message: "account not found"}

func badRequest(message string) error { return &Error{Status: http.StatusBadRequest, Message: message} }

// ratesUnavailable is a 503 with a Retry-After header in seconds.
func ratesUnavailable(retryAfter time.Duration) error {
	return &Error{http.StatusServiceUnavailable, "exchange rates are unavailable", retryAfter}
}

// userOf returns the user that the gateway authenticated, or a 401.
func userOf(r *http.Request) (string, error) {
	user := r.Header.Get("X-User")
	if user == "" {
		return "", &Error{Status: http.StatusUnauthorized, Message: "no authenticated user"}
	}
	return user, nil
}

// readUpdate decodes and checks the body of a PATCH.
func readUpdate(r *http.Request) (AccountUpdate, error) {
	var update AccountUpdate
	if err := json.NewDecoder(r.Body).Decode(&update); err != nil {
		return AccountUpdate{}, badRequest("the body is not valid JSON")
	}
	if strings.TrimSpace(update.Nickname) == "" || utf8.RuneCountInString(update.Nickname) > 40 {
		return AccountUpdate{}, badRequest("nickname must have 1 to 40 characters")
	}
	return update, nil
}

// respond answers 200 with the value as JSON, or with a problem detail when there is an error.
func respond(w http.ResponseWriter, value any, err error) {
	if err == nil {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(value)
		return
	}
	problem, ok := errors.AsType[*Error](err)
	if unknown, isUnknown := errors.AsType[*UnknownCurrencyError](err); isUnknown {
		problem = &Error{Status: http.StatusBadRequest, Message: unknown.Error()}
	} else if !ok {
		problem = &Error{Status: http.StatusInternalServerError, Message: "an unexpected error occurred"}
	}
	w.Header().Set("Content-Type", "application/problem+json")
	if problem.RetryAfter > 0 {
		w.Header().Set("Retry-After", fmt.Sprintf("%.0f", problem.RetryAfter.Seconds()))
	}
	w.WriteHeader(problem.Status)
	json.NewEncoder(w).Encode(map[string]any{
		"title": http.StatusText(problem.Status), "status": problem.Status, "detail": problem.Message,
	})
}
