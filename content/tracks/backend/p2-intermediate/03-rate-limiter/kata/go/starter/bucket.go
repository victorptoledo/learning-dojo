package ratelimit

import (
	"time"
)

// TokenBucket starts full and refills continuously. It is safe for concurrent use.
type TokenBucket struct {
	// TODO: the tokens, and when they were last counted.
}

// NewTokenBucket returns a full bucket, or ErrInvalidRate.
func NewTokenBucket(rate Rate, now func() time.Time) (*TokenBucket, error) {
	panic("todo check the rate and start full")
}

// TryAcquire takes the tokens if they are all there; otherwise it takes nothing.
func (b *TokenBucket) TryAcquire(tokens int64) bool {
	panic("todo refill, then take all of the tokens or none")
}

// Available returns the whole tokens now.
func (b *TokenBucket) Available() int64 {
	panic("todo refill, then count the whole tokens")
}

// RetryAfter returns how long until one token is available: 0 if one already is.
func (b *TokenBucket) RetryAfter() time.Duration {
	panic("todo refill, then work out the wait")
}
