package customers

import (
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
)

// NewHandler serves the customers API in two versions: the same customers in two representations.
func NewHandler(store *Store) http.Handler {
	mux := http.NewServeMux()
	mount(mux, "/customers", store, version[signupV1]{"v1", signupV1.customer, representV1})
	mount(mux, "/v2/customers", store, version[signupV2]{"v2", signupV2.customer, representV2})
	return mux
}

// version is what differs between versions: what clients send, and what they read.
type version[Signup any] struct {
	name string
	// customer checks what a client sent.
	customer func(Signup) (Customer, error)
	// represent returns the body, and may set headers of its version.
	represent func(Customer, http.Header) any
}

func mount[Signup any](mux *http.ServeMux, path string, store *Store, v version[Signup]) {
	write := func(w http.ResponseWriter, status int, customer Customer) {
		body := v.represent(customer, w.Header())
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(status)
		json.NewEncoder(w).Encode(body)
	}
	etag := func(customer Customer) string { return fmt.Sprintf(`"%s-%d"`, v.name, customer.Version) }

	mux.HandleFunc("GET "+path+"/{id}", func(w http.ResponseWriter, r *http.Request) {
		customer, err := store.Get(r.PathValue("id"))
		if err != nil {
			writeError(w, r, err)
			return
		}
		w.Header().Set("ETag", etag(customer))
		if lists(r.Header.Get("If-None-Match"), etag(customer)) {
			v.represent(customer, w.Header())
			w.WriteHeader(http.StatusNotModified)
			return
		}
		write(w, http.StatusOK, customer)
	})
	mux.HandleFunc("POST "+path, func(w http.ResponseWriter, r *http.Request) {
		var signup Signup
		if err := json.NewDecoder(r.Body).Decode(&signup); err != nil {
			writeError(w, r, fmt.Errorf("%w: the body is not the JSON of a sign-up", ErrInvalid))
			return
		}
		customer, err := v.customer(signup)
		if err != nil {
			writeError(w, r, err)
			return
		}
		customer = store.Create(customer)
		w.Header().Set("ETag", etag(customer))
		w.Header().Set("Location", fmt.Sprintf("%s/%d", path, customer.ID))
		write(w, http.StatusCreated, customer)
	})
}

// lists tells whether an If-None-Match header has the ETag, by the weak comparison.
func lists(header, etag string) bool {
	for tag := range strings.SplitSeq(header, ",") {
		tag = strings.TrimPrefix(strings.TrimSpace(tag), "W/")
		if tag == "*" || tag == etag {
			return true
		}
	}
	return false
}
