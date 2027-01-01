package resilient

import (
	"time"
)

// RetryPolicy says how often to try, and how long to wait: the waits grow by Multiplier, up to
// MaxDelay.
type RetryPolicy struct {
	MaxAttempts  int
	InitialDelay time.Duration
	Multiplier   float64
	MaxDelay     time.Duration
}

// DelayBefore returns the wait before this attempt (2 is the first retry).
func (p RetryPolicy) DelayBefore(attempt int) time.Duration {
	panic("todo compute the delay, capped at MaxDelay")
}
