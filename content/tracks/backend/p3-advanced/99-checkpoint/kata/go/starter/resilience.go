package statements

import (
	"context"
	"errors"
	"sync"
	"time"
)

// RetryPolicy allows at most MaxAttempts attempts; the waits grow up to MaxDelay.
type RetryPolicy struct {
	MaxAttempts  int
	InitialDelay time.Duration
	Multiplier   int
	MaxDelay     time.Duration
}

// DelayBefore returns the wait before this attempt (2 is the first retry).
func (p RetryPolicy) DelayBefore(attempt int) time.Duration {
	if attempt < 2 {
		return 0
	}
	delay := p.InitialDelay
	for range attempt - 2 {
		delay = min(delay*time.Duration(p.Multiplier), p.MaxDelay)
	}
	return delay
}

// ErrCircuitOpen says that the circuit is open: the call was not even attempted.
var ErrCircuitOpen = errors.New("circuit open")

// CircuitBreaker is the breaker from the Resilient Client kata. Only a *TransientError counts as a
// failure: a wrong request (an unknown currency) says nothing about the health of the service.
// Concurrent callers wait for each other here.
type CircuitBreaker struct {
	// OpenFor is how long the circuit stays open.
	OpenFor time.Duration

	threshold int
	now       func() time.Time
	mu        sync.Mutex
	failures  int
	openedAt  time.Time
}

func NewCircuitBreaker(threshold int, openFor time.Duration, now func() time.Time) *CircuitBreaker {
	return &CircuitBreaker{OpenFor: openFor, threshold: threshold, now: now}
}

// Call runs the action, or returns ErrCircuitOpen without running it.
func (b *CircuitBreaker) Call(action func() (Rate, error)) (Rate, error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	isTrial := !b.openedAt.IsZero()
	if isTrial && b.now().Before(b.openedAt.Add(b.OpenFor)) {
		return 0, ErrCircuitOpen
	}
	rate, err := action()
	if _, transient := errors.AsType[*TransientError](err); transient {
		b.failures++
		if isTrial || b.failures >= b.threshold {
			b.openedAt = b.now()
		}
	} else if err == nil {
		b.failures, b.openedAt = 0, time.Time{}
	}
	return rate, err
}

// Sleep waits between two attempts, or returns the error of a context that ends before.
type Sleep func(ctx context.Context, d time.Duration) error

// RealSleep is the Sleep for production; tests record the waits instead.
func RealSleep(ctx context.Context, d time.Duration) error {
	select {
	case <-time.After(d):
		return nil
	case <-ctx.Done():
		return ctx.Err()
	}
}
