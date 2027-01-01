package resilient

import (
	"time"
)

// State is the state of a circuit breaker.
type State int

const (
	Closed State = iota
	Open
	HalfOpen
)

func (s State) String() string { return [...]string{"CLOSED", "OPEN", "HALF_OPEN"}[s] }

// CircuitBreaker stops calling a dependency that keeps failing.
type CircuitBreaker struct {
	failureThreshold int
	openDuration     time.Duration
	now              func() time.Time
}

func NewCircuitBreaker(failureThreshold int, openDuration time.Duration, now func() time.Time) *CircuitBreaker {
	return &CircuitBreaker{failureThreshold: failureThreshold, openDuration: openDuration, now: now}
}

// State returns the current state, taking the clock into account.
func (b *CircuitBreaker) State() State {
	panic("todo return the current state")
}

// Call runs the action and returns its error, or returns ErrCircuitOpen without running it.
func (b *CircuitBreaker) Call(action func() error) error {
	panic("todo run the action through the state machine")
}
