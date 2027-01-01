package documents

import (
	"encoding/json"
	"net/http"
	"strings"
)

// NewHandler serves the documents API.
func NewHandler(store *Store) http.Handler {
	// TODO: send validators, answer 304 to a client that is up to date, and change a document only
	// for a client that knows its current version.
	api := api{store}
	mux := http.NewServeMux()
	mux.Handle("GET /documents/{id}", handler(api.get))
	mux.Handle("POST /documents", handler(api.create))
	mux.Handle("PUT /documents/{id}", handler(api.replace))
	mux.Handle("DELETE /documents/{id}", handler(api.delete))
	return mux
}

// handler is a handler that may fail before it writes anything.
type handler func(http.ResponseWriter, *http.Request) error

func (h handler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if err := h(w, r); err != nil {
		writeError(w, r, err)
	}
}

type api struct {
	store *Store
}

func (a api) get(w http.ResponseWriter, r *http.Request) error {
	document, err := a.store.Get(r.PathValue("id"))
	if err != nil {
		return err
	}
	return writeDocument(w, http.StatusOK, document)
}

func (a api) create(w http.ResponseWriter, r *http.Request) error {
	request, err := readRequest(r)
	if err != nil {
		return err
	}
	document := a.store.Create(request)
	w.Header().Set("Location", "/documents/"+document.ID)
	return writeDocument(w, http.StatusCreated, document)
}

func (a api) replace(w http.ResponseWriter, r *http.Request) error {
	read, err := a.store.Get(r.PathValue("id"))
	if err != nil {
		return err
	}
	request, err := readRequest(r)
	if err != nil {
		return err
	}
	changed, err := a.store.Replace(read, request)
	if err != nil {
		return err
	}
	return writeDocument(w, http.StatusOK, changed)
}

func (a api) delete(w http.ResponseWriter, r *http.Request) error {
	read, err := a.store.Get(r.PathValue("id"))
	if err != nil {
		return err
	}
	if err := a.store.Delete(read); err != nil {
		return err
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}

func readRequest(r *http.Request) (DocumentRequest, error) {
	var request DocumentRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil || strings.TrimSpace(request.Title) == "" {
		return DocumentRequest{}, ErrInvalid
	}
	return request, nil
}

func writeDocument(w http.ResponseWriter, status int, document Document) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(document)
}
