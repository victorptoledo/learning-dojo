package exports

import (
	"encoding/json"
	"fmt"
	"net/http"
	"slices"
	"strings"
)

const pollSeconds = "5"

// NewHandler serves the exports API: exports are started with 202 and polled on their status
// resource.
func NewHandler(partners *Partners, exporter *Exporter, jobs *BackgroundJobs, sender *WebhookSender, ticker *Ticker) http.Handler {
	webhooks := &webhookPublisher{sender: sender, jobs: jobs, ticker: ticker}
	api := api{newExports(exporter, jobs, webhooks)}
	access := partnerAccess{partners, newRateLimiter(ticker)}
	mux := http.NewServeMux()
	mux.Handle("POST /exports", access.guard("exports:write", api.create))
	mux.Handle("GET /exports/{id}", access.guard("exports:read", api.get))
	return mux
}

// exportView is the wire format: fields without a value are left out.
type exportView struct {
	ID        string       `json:"id"`
	Dataset   string       `json:"dataset"`
	Format    string       `json:"format"`
	Status    string       `json:"status"`
	ResultURL string       `json:"resultUrl,omitempty"`
	Error     *exportError `json:"error,omitempty"`
}

func viewOf(export Export) exportView {
	return exportView{export.ID, export.Dataset, export.Format, export.Status, export.ResultURL, export.Error}
}

type api struct {
	exports *exports
}

func (a api) create(w http.ResponseWriter, r *http.Request, partner Partner) error {
	request, err := readExportRequest(r)
	if err != nil {
		return err
	}
	export := a.exports.start(partner, request)
	w.Header().Set("Location", "/exports/"+export.ID)
	w.Header().Set("Retry-After", pollSeconds)
	return writeJSON(w, http.StatusAccepted, viewOf(export))
}

func (a api) get(w http.ResponseWriter, r *http.Request, partner Partner) error {
	export, err := a.exports.find(partner, r.PathValue("id"))
	if err != nil {
		return err
	}
	if export.Status == statusRunning {
		w.Header().Set("Retry-After", pollSeconds)
	}
	return writeJSON(w, http.StatusOK, viewOf(export))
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
