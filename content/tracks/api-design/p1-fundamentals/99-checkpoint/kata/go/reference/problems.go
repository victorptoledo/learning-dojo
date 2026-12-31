package orders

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

// errMalformed is a body that is not JSON.
var errMalformed = errors.New("the body is not valid JSON")

// problem is an RFC 9457 problem detail.
type problem struct {
	Type      string       `json:"type"`
	Title     string       `json:"title"`
	Status    int          `json:"status"`
	Detail    string       `json:"detail"`
	Instance  string       `json:"instance"`
	Parameter string       `json:"parameter,omitempty"`
	Errors    []FieldError `json:"errors,omitempty"`
}

// writeError answers any error with an RFC 9457 problem detail.
func writeError(w http.ResponseWriter, r *http.Request, err error) {
	p := problem{Detail: err.Error(), Instance: r.URL.Path}
	if _, ok := errors.AsType[NotFoundError](err); ok {
		p.Status, p.Type, p.Title = http.StatusNotFound, problemTypes+"order-not-found", "Order not found"
	} else if _, ok := errors.AsType[NotCancellableError](err); ok {
		p.Status, p.Type, p.Title = http.StatusConflict, problemTypes+"order-not-cancellable", "Order cannot be cancelled"
	} else if parameter, ok := errors.AsType[ParameterError](err); ok {
		p.Status, p.Type, p.Title = http.StatusBadRequest, problemTypes+"invalid-parameter", "Invalid query parameter"
		p.Parameter = parameter.Parameter
	} else if invalid, ok := errors.AsType[ValidationError](err); ok {
		p.Status, p.Type, p.Title = http.StatusBadRequest, problemTypes+"validation-error", "Invalid request"
		p.Errors = slices.SortedFunc(slices.Values(invalid.Fields), func(a, b FieldError) int {
			return cmp.Compare(a.Pointer, b.Pointer)
		})
		p.Detail = fmt.Sprintf("the request has %d invalid fields", len(p.Errors))
		if len(p.Errors) == 1 {
			p.Detail = "the request has 1 invalid field"
		}
	} else if errors.Is(err, errMalformed) {
		p.Status, p.Type, p.Title = http.StatusBadRequest, "about:blank", "Bad Request"
	} else {
		log.Printf("unexpected error on %s: %v", r.URL.Path, err)
		p.Status, p.Type, p.Title = http.StatusInternalServerError, "about:blank", "Internal Server Error"
		p.Detail = "an unexpected error occurred"
	}
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(p.Status)
	json.NewEncoder(w).Encode(p)
}
