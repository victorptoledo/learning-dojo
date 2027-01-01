package ratelimit

import (
	"errors"
	"time"
)

// Rate is the size of a bucket, and how many tokens it gets per period.
type Rate struct {
	Capacity int64
	Tokens   int64
	Period   time.Duration
}

// ErrInvalidRate is returned for a rate with a number that is not positive.
var ErrInvalidRate = errors.New("capacity, tokens and period must be positive")

// Decision is the answer for one request: allowed or not, what is left, and when to retry (0 when
// allowed).
type Decision struct {
	Allowed    bool
	Remaining  int64
	RetryAfter time.Duration
}
