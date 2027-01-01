package resilient

import (
	"sync"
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

	mu           sync.Mutex
	state        State
	failures     int
	openedAt     time.Time
	trialRunning bool
}

func NewCircuitBreaker(failureThreshold int, openDuration time.Duration, now func() time.Time) *CircuitBreaker {
	return &CircuitBreaker{failureThreshold: failureThreshold, openDuration: openDuration, now: now}
}

// State returns the current state, taking the clock into account.
func (b *CircuitBreaker) State() State {
	b.mu.Lock()
	defer b.mu.Unlock()
	return b.currentState()
}

// Call runs the action and returns its error, or returns ErrCircuitOpen without running it.
func (b *CircuitBreaker) Call(action func() error) error {
	trial, err := b.admit()
	if err != nil {
		return err
	}
	err = action()
	b.record(trial, err != nil)
	return err
}

// currentState is called with the lock held.
func (b *CircuitBreaker) currentState() State {
	if b.state == Open && !b.now().Before(b.openedAt.Add(b.openDuration)) {
		b.state = HalfOpen
	}
	return b.state
}

// admit reports whether this call is the trial, or returns ErrCircuitOpen.
func (b *CircuitBreaker) admit() (trial bool, err error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	state := b.currentState()
	if state == Open || b.trialRunning {
		return false, ErrCircuitOpen
	}
	b.trialRunning = state == HalfOpen
	return b.trialRunning, nil
}

func (b *CircuitBreaker) record(trial, failed bool) {
	b.mu.Lock()
	defer b.mu.Unlock()
	if trial {
		b.trialRunning = false
	} else if b.state != Closed {
		return // a call from before the circuit opened
	}
	if !failed {
		b.state, b.failures = Closed, 0
		return
	}
	b.failures++
	if trial || b.failures >= b.failureThreshold {
		b.state, b.openedAt = Open, b.now()
	}
}
