package statements

import (
	"net/http"
	"slices"
	"strings"
	"sync"
	"time"
)

const (
	// Objective is the share of the requests in the window that must be good.
	Objective = 0.99
	Window    = time.Hour
	// PageBurnRate pages a human: the budget burns this many times faster than the SLO allows.
	PageBurnRate = 14.4
)

// SloTracker knows the availability of the accounts API over a sliding window, and its error budget.
type SloTracker struct {
	now     func() time.Time
	mu      sync.Mutex
	samples []sample // the oldest first
}

type sample struct {
	at   time.Time
	good bool
}

func NewSloTracker(now func() time.Time) *SloTracker { return &SloTracker{now: now} }

// Record adds one finished request: good unless the server failed it.
func (s *SloTracker) Record(good bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.samples = append(s.samples, sample{s.now(), good})
}

// Report says what the requests in the window mean.
func (s *SloTracker) Report() SloReport {
	s.mu.Lock()
	defer s.mu.Unlock()
	cutoff := s.now().Add(-Window)
	s.samples = slices.DeleteFunc(s.samples, func(old sample) bool { return !old.at.After(cutoff) })
	total, good := len(s.samples), 0
	if total == 0 {
		return SloReport{Availability: 1, BudgetRemaining: 1}
	}
	for _, sample := range s.samples {
		if sample.good {
			good++
		}
	}
	burnRate := float64(total-good) / float64(total) / (1 - Objective)
	return SloReport{
		Total: total, Good: good, Availability: float64(good) / float64(total),
		BurnRate: burnRate, BudgetRemaining: 1 - burnRate, Paging: burnRate >= PageBurnRate,
	}
}

// measure records the requests to /accounts that the next handler answers.
func measure(tracker *SloTracker, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if !strings.HasPrefix(r.URL.Path, "/accounts") {
			next.ServeHTTP(w, r)
			return
		}
		recorder := &statusRecorder{w, http.StatusOK}
		good := false
		defer func() { tracker.Record(good) }()
		next.ServeHTTP(recorder, r)
		good = recorder.status < 500
	})
}

// statusRecorder remembers the status of an answer.
type statusRecorder struct {
	http.ResponseWriter
	status int
}

func (r *statusRecorder) WriteHeader(status int) {
	r.status = status
	r.ResponseWriter.WriteHeader(status)
}
