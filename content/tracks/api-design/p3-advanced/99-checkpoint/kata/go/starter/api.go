package exports

import (
	"encoding/json"
	"fmt"
	"net/http"
	"slices"
	"strings"
	"sync"
)

// NewHandler serves the exports API. This is the first version, written in a hurry: the key travels
// in the query string, the export runs inside the request (minutes, in production), and any partner
// can read any export.
func NewHandler(partners *Partners, exporter *Exporter, jobs *BackgroundJobs, sender *WebhookSender, ticker *Ticker) http.Handler {
	api := &api{partners: partners, exporter: exporter, exports: map[string]exportView{}}
	mux := http.NewServeMux()
	mux.Handle("POST /exports", handler(api.create))
	mux.Handle("GET /exports/{id}", handler(api.get))
	return mux
}

// handler is a handler that may fail before it writes anything.
type handler func(http.ResponseWriter, *http.Request) error

func (h handler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if err := h(w, r); err != nil {
		writeError(w, err)
	}
}

type exportView struct {
	ID        string `json:"id"`
	Dataset   string `json:"dataset"`
	Format    string `json:"format"`
	Status    string `json:"status"`
	ResultURL string `json:"resultUrl"`
}

type api struct {
	partners *Partners
	exporter *Exporter
	mu       sync.Mutex
	exports  map[string]exportView
}

func (a *api) create(w http.ResponseWriter, r *http.Request) error {
	if _, ok := a.partners.Authenticate(r.URL.Query().Get("apiKey")); !ok {
		w.WriteHeader(http.StatusUnauthorized)
		return nil
	}
	request, err := readExportRequest(r)
	if err != nil {
		return err
	}
	a.mu.Lock()
	defer a.mu.Unlock()
	id := fmt.Sprintf("exp_%d", len(a.exports)+1)
	url, err := a.exporter.Run(id, request.Dataset, request.Format)
	if err != nil {
		return err
	}
	a.exports[id] = exportView{id, request.Dataset, request.Format, "SUCCEEDED", url}
	return writeJSON(w, http.StatusOK, a.exports[id])
}

func (a *api) get(w http.ResponseWriter, r *http.Request) error {
	a.mu.Lock()
	defer a.mu.Unlock()
	export, ok := a.exports[r.PathValue("id")]
	if !ok {
		http.NotFound(w, r)
		return nil
	}
	return writeJSON(w, http.StatusOK, export)
}

type exportRequest struct {
	Dataset string `json:"dataset"`
	Format  string `json:"format"`
}

func readExportRequest(r *http.Request) (exportRequest, error) {
	var request exportRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return request, fmt.Errorf("%w: %w", ErrInvalid, err)
	}
	datasets, formats := []string{"orders", "customers", "invoices"}, []string{"csv", "ndjson"}
	if !slices.Contains(datasets, request.Dataset) || !slices.Contains(formats, request.Format) {
		return request, fmt.Errorf("%w: send a dataset (%s) and a format (%s)", ErrInvalid,
			strings.Join(datasets, ", "), strings.Join(formats, ", "))
	}
	return request, nil
}

func writeJSON(w http.ResponseWriter, status int, body any) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(body)
}
