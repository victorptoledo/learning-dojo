package canary

import (
	"errors"
)

// Decision is what to do with the canary.
type Decision int

const (
	Promote Decision = iota
	Hold
	Rollback
)

func (d Decision) String() string { return [...]string{"Promote", "Hold", "Rollback"}[d] }

// Window is what one side of the comparison saw during the observation window.
type Window struct {
	Requests, Errors int64
	LatenciesMs      []int64
}

// Thresholds is what the canary must respect.
type Thresholds struct {
	MinRequests          int64   // the traffic (at least 1) each side needs before a decision means anything
	MaxErrorRateIncrease float64 // in absolute terms: 0.01 is one point
	MaxLatencyIncrease   float64 // of the p99, relative to the baseline: 0.2 is 20 %
}

type Verdict struct {
	Decision Decision
	Reasons  []string
}

type OrderStatus int

const (
	Open OrderStatus = iota
	Closed
	Cancelled
)

// Order is the order as the new checkout models it.
type Order struct {
	ID, Customer string
	Status       OrderStatus
	TotalCents   int64
}

// LegacyDataError says which field of a legacy record could not be translated.
type LegacyDataError struct {
	Field, Problem string
}

func (e *LegacyDataError) Error() string { return e.Field + " " + e.Problem }

// ErrRolledBack is returned for a promotion after a rollback.
var ErrRolledBack = errors.New("rolled back: reset before promoting again")
