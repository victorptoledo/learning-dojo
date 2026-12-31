package bank

import (
	"cmp"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net/http"
	"slices"
)

// problemTypes is the base of every problem type URI.
const problemTypes = "https://api.dojo.example/problems/"

// errMalformed is a body that is not JSON, and errNoResource a path that the API does not have.
var (
	errMalformed  = errors.New("the body is not valid JSON")
	errNoResource = errors.New("there is no such resource")
)

// problem is an RFC 9457 problem detail.
type problem struct {
	Type      string       `json:"type"`
	Title     string       `json:"title"`
	Status    int          `json:"status"`
	Detail    string       `json:"detail"`
	Instance  string       `json:"instance"`
	Balance   *int64       `json:"balance,omitempty"`
	Requested *int64       `json:"requested,omitempty"`
	Errors    []FieldError `json:"errors,omitempty"`
}

// writeError answers any error with an RFC 9457 problem detail.
func writeError(w http.ResponseWriter, r *http.Request, err error) {
	p := problem{Detail: err.Error(), Instance: r.URL.Path}
	if _, ok := errors.AsType[AccountNotFoundError](err); ok {
		p.Status, p.Type, p.Title = http.StatusNotFound, problemTypes+"account-not-found", "Account not found"
	} else if _, ok := errors.AsType[AccountFrozenError](err); ok {
		p.Status, p.Type, p.Title = http.StatusConflict, problemTypes+"account-frozen", "Account frozen"
	} else if funds, ok := errors.AsType[InsufficientFundsError](err); ok {
		p.Status, p.Type, p.Title = http.StatusUnprocessableEntity, problemTypes+"insufficient-funds", "Insufficient funds"
		p.Balance, p.Requested = &funds.BalanceCents, &funds.RequestedCents
	} else if invalid, ok := errors.AsType[ValidationError](err); ok {
		p.Status, p.Type, p.Title = http.StatusBadRequest, problemTypes+"validation-error", "Invalid request"
		p.Errors = slices.SortedFunc(slices.Values(invalid.Fields), func(a, b FieldError) int {
			return cmp.Compare(a.Pointer, b.Pointer)
		})
		p.Detail = fmt.Sprintf("the request has %d invalid fields", len(p.Errors))
		if len(p.Errors) == 1 {
			p.Detail = "the request has 1 invalid field"
		}
	} else {
		p.Type = "about:blank"
		switch {
		case errors.Is(err, errMalformed):
			p.Status = http.StatusBadRequest
		case errors.Is(err, errNoResource):
			p.Status = http.StatusNotFound
		default:
			// Anything else is our bug: log it, and tell the client nothing about our internals.
			log.Printf("unexpected error on %s: %v", r.URL.Path, err)
			p.Status, p.Detail = http.StatusInternalServerError, "an unexpected error occurred"
		}
		p.Title = http.StatusText(p.Status)
	}
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(p.Status)
	json.NewEncoder(w).Encode(p)
}
