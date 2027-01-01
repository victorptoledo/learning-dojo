package articles

import (
	"fmt"
	"mime"
	"net/http"
	"strconv"
)

// NewHandler serves GET, HEAD and PUT /articles/{id}, with the HTTP rules of the README.
func NewHandler(store *Store) http.Handler {
	api := &api{store}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /articles/{id}", api.get)
	mux.HandleFunc("PUT /articles/{id}", api.put)
	return mux
}

type api struct {
	store *Store
}

func (a *api) get(w http.ResponseWriter, r *http.Request) {
	article, ok := a.find(r)
	if !ok {
		http.NotFound(w, r)
		return
	}
	w.Header().Set("ETag", etag(article))
	if r.Header.Get("If-None-Match") == etag(article) {
		w.WriteHeader(http.StatusNotModified)
		return
	}
	w.Header().Set("Cache-Control", "max-age=60")
	writeJSON(w, http.StatusOK, article)
}

func (a *api) put(w http.ResponseWriter, r *http.Request) {
	if mediaType, _, err := mime.ParseMediaType(r.Header.Get("Content-Type")); err != nil || mediaType != "application/json" {
		http.Error(w, "send application/json", http.StatusUnsupportedMediaType)
		return
	}
	article, ok := a.find(r)
	if !ok {
		http.NotFound(w, r)
		return
	}
	if ifMatch := r.Header.Get("If-Match"); ifMatch != "" && ifMatch != etag(article) {
		http.Error(w, "the article changed since you read it", http.StatusPreconditionFailed)
		return
	}
	update, err := readUpdate(r)
	if err != nil {
		http.Error(w, "the body is not valid JSON", http.StatusBadRequest)
		return
	}
	saved := a.store.Update(article, update)
	w.Header().Set("ETag", etag(saved))
	writeJSON(w, http.StatusOK, saved)
}

func (a *api) find(r *http.Request) (Article, bool) {
	id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
	if err != nil {
		return Article{}, false
	}
	return a.store.Find(id)
}

func etag(article Article) string {
	return fmt.Sprintf(`"v%d"`, article.Version)
}
