package links

import (
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
)

// NewHandler serves the url shortener.
func NewHandler(shortener *Shortener) http.Handler {
	api := &api{shortener}
	mux := http.NewServeMux()
	mux.HandleFunc("POST /links", api.create)
	mux.HandleFunc("GET /links/top", api.top)
	mux.HandleFunc("GET /links/{code}", api.stats)
	mux.HandleFunc("GET /{code}", api.follow)
	return mux
}

type api struct {
	shortener *Shortener
}

func (a *api) create(w http.ResponseWriter, r *http.Request) {
	var request NewLink
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		writeError(w, err)
		return
	}
	link, err := a.shortener.Create(request)
	if err != nil {
		writeError(w, err)
		return
	}
	w.Header().Set("Location", "/links/"+link.Code)
	writeJSON(w, http.StatusCreated, link)
}

func (a *api) top(w http.ResponseWriter, r *http.Request) {
	limit := 10
	if text := r.URL.Query().Get("limit"); text != "" {
		var err error
		if limit, err = strconv.Atoi(text); err != nil || limit < 1 || limit > 100 {
			writeError(w, errors.New("limit must be 1 to 100"))
			return
		}
	}
	writeJSON(w, http.StatusOK, a.shortener.Top(limit))
}

func (a *api) stats(w http.ResponseWriter, r *http.Request) {
	link, err := a.shortener.Find(r.PathValue("code"))
	if err != nil {
		writeError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, link)
}

func (a *api) follow(w http.ResponseWriter, r *http.Request) {
	target, err := a.shortener.Follow(r.PathValue("code"))
	if err != nil {
		writeError(w, err)
		return
	}
	http.Redirect(w, r, target, http.StatusFound)
}
