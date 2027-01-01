package exports

import (
	"fmt"
	"net/http"
	"sync"
)

const (
	statusRunning   = "RUNNING"
	statusSucceeded = "SUCCEEDED"
	statusFailed    = "FAILED"
)

// Export is a long-running operation: created running, finished by a background job.
type Export struct {
	ID        string
	Partner   Partner
	Dataset   string
	Format    string
	Status    string
	ResultURL string
	Error     *exportError
}

type exportError struct {
	Type   string `json:"type"`
	Title  string `json:"title"`
	Detail string `json:"detail"`
}

type exports struct {
	exporter *Exporter
	jobs     *BackgroundJobs
	webhooks *webhookPublisher

	mu   sync.Mutex
	byID map[string]Export
}

func newExports(exporter *Exporter, jobs *BackgroundJobs, webhooks *webhookPublisher) *exports {
	return &exports{exporter: exporter, jobs: jobs, webhooks: webhooks, byID: map[string]Export{}}
}

func (e *exports) start(partner Partner, request exportRequest) Export {
	e.mu.Lock()
	defer e.mu.Unlock()
	export := Export{
		ID: fmt.Sprintf("exp_%d", len(e.byID)+1), Partner: partner, Dataset: request.Dataset, Format: request.Format,
		Status: statusRunning,
	}
	e.byID[export.ID] = export
	e.jobs.Submit(func() { e.finish(export) })
	return export
}

// find returns the partner's own export; someone else's is as unknown as one that does not exist.
func (e *exports) find(partner Partner, id string) (Export, error) {
	e.mu.Lock()
	defer e.mu.Unlock()
	export, ok := e.byID[id]
	if !ok || export.Partner.ID != partner.ID {
		return Export{}, problemError{
			status: http.StatusNotFound, kind: "export-not-found", title: "Export not found", detail: "no export " + id,
		}
	}
	return export, nil
}

func (e *exports) finish(export Export) {
	url, err := e.exporter.Run(export.ID, export.Dataset, export.Format)
	event := "export.succeeded"
	export.Status, export.ResultURL = statusSucceeded, url
	if err != nil {
		event = "export.failed"
		export.Status = statusFailed
		export.Error = &exportError{problemTypes + "export-failed", "Export failed", err.Error()}
	}
	e.mu.Lock()
	e.byID[export.ID] = export
	e.mu.Unlock()
	e.webhooks.publish(export.Partner, event, eventData{export.ID, export.Status, export.ResultURL})
}
