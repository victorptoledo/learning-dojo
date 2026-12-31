package catalog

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

// absoluteURL is the full URL of a path on the server that got the request.
func absoluteURL(r *http.Request, path string) string {
	scheme := "http"
	if r.TLS != nil {
		scheme = "https"
	}
	return scheme + "://" + r.Host + path
}
