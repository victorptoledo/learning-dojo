package links

import (
	"net/http"
)

// NewHandler serves the url shortener.
func NewHandler(shortener *Shortener) http.Handler {
	// TODO: add the four endpoints of the README.
	return http.NewServeMux()
}
