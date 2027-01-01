package ratelimit

import (
	"time"
)

// RateLimiter has one token bucket per client: an API key, a user id or an IP address.
type RateLimiter struct {
	// TODO: the buckets, and what a new one needs.
}

// NewRateLimiter returns a limiter without buckets, or ErrInvalidRate.
func NewRateLimiter(rate Rate, now func() time.Time) (*RateLimiter, error) {
	panic("todo check the rate and remember it")
}

// Check decides one request of a client.
func (l *RateLimiter) Check(client string) Decision {
	panic("todo decide with the bucket of the client")
}
