package catalog

import (
	"encoding/json"
	"fmt"
	"net/http"
	"strconv"
)

// NewHandler serves the catalog as resources: the collection /products and one /products/{id}
// per product.
func NewHandler(store *Store) http.Handler {
	api := &api{store}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /products", api.list)
	mux.HandleFunc("POST /products", api.create)
	mux.HandleFunc("GET /products/{id}", api.get)
	mux.HandleFunc("PUT /products/{id}", api.replace)
	mux.HandleFunc("DELETE /products/{id}", api.delete)
	return mux
}

type api struct {
	store *Store
}

func (a *api) list(w http.ResponseWriter, r *http.Request) {
	if query := r.URL.Query(); query.Has("category") {
		writeJSON(w, http.StatusOK, a.store.InCategory(query.Get("category")))
		return
	}
	writeJSON(w, http.StatusOK, a.store.All())
}

func (a *api) get(w http.ResponseWriter, r *http.Request) {
	product, ok := a.store.Find(pathID(r))
	writeFound(w, product, ok)
}

func (a *api) create(w http.ResponseWriter, r *http.Request) {
	request, ok := readProduct(w, r)
	if !ok {
		return
	}
	product := a.store.Create(request)
	w.Header().Set("Location", absoluteURL(r, fmt.Sprintf("/products/%d", product.ID)))
	writeJSON(w, http.StatusCreated, product)
}

func (a *api) replace(w http.ResponseWriter, r *http.Request) {
	request, ok := readProduct(w, r)
	if !ok {
		return
	}
	product, ok := a.store.Replace(pathID(r), request)
	writeFound(w, product, ok)
}

func (a *api) delete(w http.ResponseWriter, r *http.Request) {
	if !a.store.Delete(pathID(r)) {
		http.Error(w, "no such product", http.StatusNotFound)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

// pathID is the id in the path, or 0, which no product has.
func pathID(r *http.Request) int64 {
	id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
	if err != nil {
		return 0
	}
	return id
}

// readProduct decodes and checks the body; it answers 400 itself when the body is not valid.
func readProduct(w http.ResponseWriter, r *http.Request) (ProductRequest, bool) {
	var request ProductRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil || !request.Valid() {
		http.Error(w, "invalid product", http.StatusBadRequest)
		return ProductRequest{}, false
	}
	return request, true
}

func writeFound(w http.ResponseWriter, product Product, ok bool) {
	if !ok {
		http.Error(w, "no such product", http.StatusNotFound)
		return
	}
	writeJSON(w, http.StatusOK, product)
}
