package billing

import (
	"crypto/rand"
	"encoding/json"
	"errors"
	"log"
	"net/http"
)

// ErrInvalid is a request that breaks the contract.
var ErrInvalid = errors.New("invalid request")

// problemError is a mistake of the client, with everything its problem says.
type problemError struct {
	status              int
	kind, title, detail string
}

func (e problemError) Error() string { return e.detail }

// writeError answers with a problem detail (RFC 9457): precise for the client's mistakes, silent
// about our own.
func writeError(w http.ResponseWriter, r *http.Request, err error) {
	instance := ""
	problem, isMistake := errors.AsType[problemError](err)
	switch {
	case isMistake:
	case errors.Is(err, ErrUnauthorized):
		w.Header().Set("WWW-Authenticate", `Bearer error="invalid_token"`)
		problem = problemError{http.StatusUnauthorized, "unauthorized", "Unauthorized", err.Error()}
	case errors.Is(err, ErrInvalid):
		problem = problemError{http.StatusBadRequest, "invalid-request", "Invalid request", err.Error()}
	case errors.Is(err, ErrGatewayUnavailable):
		w.Header().Set("Retry-After", "30")
		problem = problemError{
			http.StatusServiceUnavailable, "payment-provider-unavailable", "Payment provider unavailable",
			"the provider is not answering; nothing was charged, retry later with the same key",
		}
	default:
		// Our own bugs: log everything, tell the client nothing but an ID to quote.
		instance = "urn:dojo:incident:" + rand.Text()
		log.Printf("unexpected error %s on %s %s: %v", instance, r.Method, r.URL.Path, err)
		problem = problemError{
			http.StatusInternalServerError, "internal-error", "Internal Server Error",
			"something went wrong on our side; quote the instance if you contact support",
		}
	}
	body := map[string]any{
		"type": "https://api.dojo.example/problems/" + problem.kind, "title": problem.title,
		"status": problem.status, "detail": problem.detail,
	}
	if instance != "" {
		body["instance"] = instance
	}
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(problem.status)
	json.NewEncoder(w).Encode(body)
}
