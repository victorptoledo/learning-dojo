// Package shortener is a URL shortener whose links are kept in a file. See README.md.
package shortener

import (
	"errors"
	"net/http"
)

// Service answers the HTTP API and keeps every link in its data file.
type Service struct{}

// Open loads the links kept in dataFile, creating the file when it does not exist.
func Open(dataFile, baseURL string) (*Service, error) {
	return nil, errors.New("todo: write Open")
}

func (s *Service) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	http.Error(w, "todo: write the API", http.StatusNotImplemented)
}

// Close closes the data file.
func (s *Service) Close() error {
	return nil
}
