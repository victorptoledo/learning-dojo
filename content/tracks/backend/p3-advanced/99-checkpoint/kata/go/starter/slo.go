package statements

import (
	"net/http"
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
	now func() time.Time
}

func NewSloTracker(now func() time.Time) *SloTracker { return &SloTracker{now: now} }

// Record adds one finished request: good unless the server failed it.
func (s *SloTracker) Record(good bool) {
	panic("todo remember the request and its time")
}

// Report says what the requests in the window mean.
func (s *SloTracker) Report() SloReport {
	panic("todo look at the requests in the window")
}

// measure records the requests to /accounts that the next handler answers.
func measure(tracker *SloTracker, next http.Handler) http.Handler {
	// TODO: record the requests.
	_ = tracker
	return next
}
