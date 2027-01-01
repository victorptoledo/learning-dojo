package customers

import (
	"encoding/json"
	"fmt"
	"net/http"
)

// NewHandler serves the customers API.
func NewHandler(store *Store) http.Handler {
	// TODO: this broke the clients of version 1. Give each version its own representation.
	mux := http.NewServeMux()
	mux.HandleFunc("GET /customers/{id}", func(w http.ResponseWriter, r *http.Request) {
		customer, err := store.Get(r.PathValue("id"))
		if err != nil {
			writeError(w, r, err)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(customer)
	})
	mux.HandleFunc("POST /customers", func(w http.ResponseWriter, r *http.Request) {
		var customer Customer
		if err := json.NewDecoder(r.Body).Decode(&customer); err != nil {
			writeError(w, r, ErrInvalid)
			return
		}
		customer = store.Create(customer)
		w.Header().Set("Content-Type", "application/json")
		w.Header().Set("Location", fmt.Sprintf("/customers/%d", customer.ID))
		w.WriteHeader(http.StatusCreated)
		json.NewEncoder(w).Encode(customer)
	})
	return mux
}
