package ratelimit

import (
	"math"
	"sync"
	"time"
)

// TokenBucket starts full and refills continuously. It is safe for concurrent use.
//
// Tokens are counted in nanoseconds of refill, so the arithmetic is exact: one token is worth
// Period units, and every elapsed nanosecond adds Tokens units.
type TokenBucket struct {
	rate Rate
	full int64
	now  func() time.Time

	mu    sync.Mutex
	units int64
	last  time.Time
}

// NewTokenBucket returns a full bucket, or ErrInvalidRate.
func NewTokenBucket(rate Rate, now func() time.Time) (*TokenBucket, error) {
	if rate.Capacity < 1 || rate.Tokens < 1 || rate.Period < 1 || rate.Capacity > math.MaxInt64/int64(rate.Period) {
		return nil, ErrInvalidRate
	}
	full := rate.Capacity * int64(rate.Period)
	return &TokenBucket{rate: rate, full: full, now: now, units: full, last: now()}, nil
}

// TryAcquire takes the tokens if they are all there; otherwise it takes nothing.
func (b *TokenBucket) TryAcquire(tokens int64) bool {
	b.mu.Lock()
	defer b.mu.Unlock()
	b.refill()
	if tokens > b.units/int64(b.rate.Period) {
		return false
	}
	b.units -= tokens * int64(b.rate.Period)
	return true
}

// Available returns the whole tokens now.
func (b *TokenBucket) Available() int64 {
	b.mu.Lock()
	defer b.mu.Unlock()
	b.refill()
	return b.units / int64(b.rate.Period)
}

// RetryAfter returns how long until one token is available: 0 if one already is.
func (b *TokenBucket) RetryAfter() time.Duration {
	b.mu.Lock()
	defer b.mu.Unlock()
	b.refill()
	missing := max(0, int64(b.rate.Period)-b.units)
	return time.Duration((missing + b.rate.Tokens - 1) / b.rate.Tokens)
}

// refill adds the units of the time since the last call. It needs the mutex.
func (b *TokenBucket) refill() {
	now := b.now()
	elapsed := int64(now.Sub(b.last))
	if elapsed > (b.full-b.units)/b.rate.Tokens {
		b.units = b.full
	} else {
		b.units += elapsed * b.rate.Tokens
	}
	b.last = now
}
