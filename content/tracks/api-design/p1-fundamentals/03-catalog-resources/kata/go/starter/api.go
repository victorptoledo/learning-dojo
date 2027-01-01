package catalog

import (
	"encoding/json"
	"net/http"
)

// NewHandler serves the catalog as it was first written: one POST per action, and always 200 OK.
func NewHandler(store *Store) http.Handler {
	// TODO: replace these endpoints with the resources of the README.
	mux := http.NewServeMux()
	mux.HandleFunc("POST /getProducts", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "products": store.All()})
	})
	mux.HandleFunc("POST /createProduct", func(w http.ResponseWriter, r *http.Request) {
		var request ProductRequest
		if err := json.NewDecoder(r.Body).Decode(&request); err != nil || !request.Valid() {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "error": "invalid product"})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "product": store.Create(request)})
	})
	mux.HandleFunc("POST /deleteProduct", func(w http.ResponseWriter, r *http.Request) {
		var request struct{ ID int64 }
		err := json.NewDecoder(r.Body).Decode(&request)
		writeJSON(w, http.StatusOK, map[string]any{"ok": err == nil && store.Delete(request.ID)})
	})
	return mux
}
