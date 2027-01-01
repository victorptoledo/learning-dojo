package articles

import (
	"encoding/json"
	"net/http"
)

// writeJSON answers with a status and a JSON body. Set other headers before calling it.
func writeJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(body)
}

// readUpdate decodes the body of a PUT.
func readUpdate(r *http.Request) (ArticleUpdate, error) {
	var update ArticleUpdate
	err := json.NewDecoder(r.Body).Decode(&update)
	return update, err
}
