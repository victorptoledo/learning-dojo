package articles

import (
	"net/http"
)

// NewHandler serves GET, HEAD and PUT /articles/{id}, with the HTTP rules of the README.
func NewHandler(store *Store) http.Handler {
	// TODO: add the routes: mux.HandleFunc("GET /articles/{id}", ...)
	mux := http.NewServeMux()
	return mux
}
