package ratelimit_test

import (
	"errors"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"dojo/ratelimit"
)

// clock is a clock the tests move by hand.
type clock struct {
	time time.Time
}

func newClock() *clock { return &clock{time.Date(2026, time.November, 14, 10, 0, 0, 0, time.UTC)} }

func (c *clock) now() time.Time { return c.time }

func (c *clock) advance(d time.Duration) { c.time = c.time.Add(d) }

func newBucket(t *testing.T, clock *clock, capacity, tokens int64, period time.Duration) *ratelimit.TokenBucket {
	t.Helper()
	bucket, err := ratelimit.NewTokenBucket(ratelimit.Rate{Capacity: capacity, Tokens: tokens, Period: period}, clock.now)
	if err != nil {
		t.Fatal(err)
	}
	return bucket
}

func wantAvailable(t *testing.T, bucket *ratelimit.TokenBucket, want int64) {
	t.Helper()
	if got := bucket.Available(); got != want {
		t.Errorf("Available() = %d, want %d", got, want)
	}
}

func wantRetryAfter(t *testing.T, bucket *ratelimit.TokenBucket, want time.Duration) {
	t.Helper()
	if got := bucket.RetryAfter(); got != want {
		t.Errorf("RetryAfter() = %v, want %v", got, want)
	}
}

func wantAcquire(t *testing.T, bucket *ratelimit.TokenBucket, tokens int64, want bool) {
	t.Helper()
	if got := bucket.TryAcquire(tokens); got != want {
		t.Errorf("TryAcquire(%d) = %t, want %t", tokens, got, want)
	}
}

func TestABucketStartsFullAndRefusesWhenEmpty(t *testing.T) {
	bucket := newBucket(t, newClock(), 3, 1, time.Second)
	wantAvailable(t, bucket, 3)
	for range 3 {
		wantAcquire(t, bucket, 1, true)
	}
	wantAcquire(t, bucket, 1, false)
	wantAvailable(t, bucket, 0)
}

func TestItRefillsContinuouslyAndNeverAboveCapacity(t *testing.T) {
	clock := newClock()
	bucket := newBucket(t, clock, 10, 5, time.Second)
	wantAcquire(t, bucket, 10, true)
	clock.advance(500 * time.Millisecond)
	wantAvailable(t, bucket, 2) // 5 per second for half a second is 2.5 tokens
	clock.advance(100 * time.Millisecond)
	wantAvailable(t, bucket, 3)
	clock.advance(time.Hour)
	wantAvailable(t, bucket, 10)
}

func TestManySmallStepsAddUpExactly(t *testing.T) {
	clock := newClock()
	bucket := newBucket(t, clock, 10, 3, time.Second)
	bucket.TryAcquire(10)
	for range 999 {
		clock.advance(time.Millisecond)
		bucket.Available()
	}
	wantAvailable(t, bucket, 2)
	clock.advance(time.Millisecond)
	wantAvailable(t, bucket, 3)
}

func TestAVeryLongPauseFillsTheBucketWithoutOverflowing(t *testing.T) {
	clock := newClock()
	bucket := newBucket(t, clock, 1000, 1000, time.Second)
	bucket.TryAcquire(1000)
	clock.advance(30 * 365 * 24 * time.Hour)
	wantAvailable(t, bucket, 1000)
}

func TestRetryAfterSaysHowLongUntilTheNextToken(t *testing.T) {
	clock := newClock()
	bucket := newBucket(t, clock, 5, 5, time.Second)
	wantRetryAfter(t, bucket, 0)
	bucket.TryAcquire(5)
	wantRetryAfter(t, bucket, 200*time.Millisecond)
	clock.advance(150 * time.Millisecond)
	wantRetryAfter(t, bucket, 50*time.Millisecond)
	clock.advance(50 * time.Millisecond)
	wantRetryAfter(t, bucket, 0)
}

func TestWaitingForRetryAfterIsAlwaysEnough(t *testing.T) {
	clock := newClock()
	bucket := newBucket(t, clock, 3, 3, time.Second)
	bucket.TryAcquire(3)
	clock.advance(bucket.RetryAfter())
	wantAvailable(t, bucket, 1) // the wait is rounded up, not down
}

func TestAcquiringSeveralTokensIsAllOrNothing(t *testing.T) {
	bucket := newBucket(t, newClock(), 5, 1, time.Second)
	wantAcquire(t, bucket, 3, true)
	wantAcquire(t, bucket, 3, false)
	wantAvailable(t, bucket, 2) // a refused request takes nothing
}

func TestImpossibleRatesAreRejected(t *testing.T) {
	for _, rate := range []ratelimit.Rate{
		{Capacity: 0, Tokens: 1, Period: time.Second},
		{Capacity: 1, Tokens: 0, Period: time.Second},
		{Capacity: 1, Tokens: 1, Period: 0},
	} {
		if _, err := ratelimit.NewTokenBucket(rate, time.Now); !errors.Is(err, ratelimit.ErrInvalidRate) {
			t.Errorf("NewTokenBucket(%+v): error %v, want ErrInvalidRate", rate, err)
		}
		if _, err := ratelimit.NewRateLimiter(rate, time.Now); !errors.Is(err, ratelimit.ErrInvalidRate) {
			t.Errorf("NewRateLimiter(%+v): error %v, want ErrInvalidRate", rate, err)
		}
	}
}

func newLimiter(t *testing.T, clock *clock, capacity int64, period time.Duration) *ratelimit.RateLimiter {
	t.Helper()
	limiter, err := ratelimit.NewRateLimiter(ratelimit.Rate{Capacity: capacity, Tokens: 1, Period: period}, clock.now)
	if err != nil {
		t.Fatal(err)
	}
	return limiter
}

func TestTheLimiterKeepsOneBucketPerClient(t *testing.T) {
	clock := newClock()
	limiter := newLimiter(t, clock, 2, 10*time.Second)
	check := func(client string, want ratelimit.Decision) {
		t.Helper()
		if got := limiter.Check(client); got != want {
			t.Errorf("Check(%q) = %+v, want %+v", client, got, want)
		}
	}
	check("ada", ratelimit.Decision{Allowed: true, Remaining: 1})
	check("ada", ratelimit.Decision{Allowed: true, Remaining: 0})
	check("ada", ratelimit.Decision{RetryAfter: 10 * time.Second})
	check("linus", ratelimit.Decision{Allowed: true, Remaining: 1})
	clock.advance(4 * time.Second)
	check("ada", ratelimit.Decision{RetryAfter: 6 * time.Second})
	clock.advance(6 * time.Second)
	check("ada", ratelimit.Decision{Allowed: true, Remaining: 0})
}

func TestConcurrentRequestsNeverGetMoreThanTheCapacity(t *testing.T) {
	limiter := newLimiter(t, newClock(), 100, time.Hour)
	var allowed atomic.Int64
	var group sync.WaitGroup
	for range 16 {
		group.Go(func() {
			for range 500 {
				if limiter.Check("hot-key").Allowed {
					allowed.Add(1)
				}
			}
		})
	}
	group.Wait()
	if allowed.Load() != 100 {
		t.Errorf("%d requests were allowed, want 100", allowed.Load())
	}
}
