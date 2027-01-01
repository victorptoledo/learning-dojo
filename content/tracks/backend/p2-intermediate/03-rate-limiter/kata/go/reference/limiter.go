package ratelimit

import (
	"sync"
	"time"
)

// RateLimiter has one token bucket per client: an API key, a user id or an IP address.
type RateLimiter struct {
	newBucket func() (*TokenBucket, error)

	mu      sync.Mutex
	buckets map[string]*TokenBucket
}

// NewRateLimiter returns a limiter without buckets, or ErrInvalidRate.
func NewRateLimiter(rate Rate, now func() time.Time) (*RateLimiter, error) {
	newBucket := func() (*TokenBucket, error) { return NewTokenBucket(rate, now) }
	if _, err := newBucket(); err != nil {
		return nil, err
	}
	return &RateLimiter{newBucket: newBucket, buckets: map[string]*TokenBucket{}}, nil
}

// Check decides one request of a client.
func (l *RateLimiter) Check(client string) Decision {
	l.mu.Lock()
	defer l.mu.Unlock()
	bucket, ok := l.buckets[client]
	if !ok {
		bucket, _ = l.newBucket() // NewRateLimiter checked the rate
		l.buckets[client] = bucket
	}
	allowed := bucket.TryAcquire(1)
	decision := Decision{Allowed: allowed, Remaining: bucket.Available()}
	if !allowed {
		decision.RetryAfter = bucket.RetryAfter()
	}
	return decision
}
