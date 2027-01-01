package documents

import (
	"encoding/json"
	"fmt"
	"net/http"
	"regexp"
	"slices"
	"strconv"
	"strings"
)

var entityTag = regexp.MustCompile(`(?:W/)?"[^"]*"|\*`)

// NewHandler serves the documents API.
func NewHandler(store *Store) http.Handler {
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
	if isCurrent(document, r.Header) {
		setValidators(w, document)
		w.WriteHeader(http.StatusNotModified)
		return nil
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
	read, err := a.matching(r)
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
	read, err := a.matching(r)
	if err != nil {
		return err
	}
	if err := a.store.Delete(read); err != nil {
		return err
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}

// matching returns the document in the path, if it is the one the client read. A weak tag never
// matches.
func (a api) matching(r *http.Request) (Document, error) {
	document, err := a.store.Get(r.PathValue("id"))
	if err != nil {
		return Document{}, err
	}
	ifMatch := r.Header.Get("If-Match")
	if ifMatch == "" {
		return Document{}, ErrPreconditionRequired
	}
	for _, tag := range entityTag.FindAllString(ifMatch, -1) {
		if tag == "*" || tag == etag(document) {
			return document, nil
		}
	}
	return Document{}, ErrPreconditionFailed
}

// isCurrent tells whether the client already has this version of the document.
func isCurrent(document Document, header http.Header) bool {
	if noneMatch := header.Get("If-None-Match"); noneMatch != "" {
		return slices.ContainsFunc(entityTag.FindAllString(noneMatch, -1), func(tag string) bool {
			return tag == "*" || strings.TrimPrefix(tag, "W/") == etag(document)
		})
	}
	since, err := http.ParseTime(header.Get("If-Modified-Since"))
	return err == nil && !document.UpdatedAt.After(since)
}

func etag(document Document) string {
	return fmt.Sprintf("%q", strconv.FormatInt(document.Version, 10))
}

func setValidators(w http.ResponseWriter, document Document) {
	w.Header().Set("ETag", etag(document))
	w.Header().Set("Last-Modified", document.UpdatedAt.Format(http.TimeFormat))
	w.Header().Set("Cache-Control", "no-cache, private")
}

func readRequest(r *http.Request) (DocumentRequest, error) {
	var request DocumentRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil || strings.TrimSpace(request.Title) == "" {
		return DocumentRequest{}, ErrInvalid
	}
	return request, nil
}

func writeDocument(w http.ResponseWriter, status int, document Document) error {
	setValidators(w, document)
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(document)
}
