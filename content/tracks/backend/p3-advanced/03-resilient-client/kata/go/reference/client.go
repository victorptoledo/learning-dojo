package resilient

import (
	"context"
	"errors"
	"time"
)

// ResilientClient calls through the circuit breaker and retries transient failures with backoff.
type ResilientClient struct {
	retry   RetryPolicy
	breaker *CircuitBreaker
	sleep   func(context.Context, time.Duration) error
}

func NewResilientClient(
	retry RetryPolicy, breaker *CircuitBreaker, sleep func(context.Context, time.Duration) error,
) *ResilientClient {
	return &ResilientClient{retry, breaker, sleep}
}

// Execute returns nil as soon as one attempt works.
func (c *ResilientClient) Execute(ctx context.Context, call func(context.Context) error) error {
	for attempt := 1; ; attempt++ {
		err := c.breaker.Call(func() error { return call(ctx) })
		if !errors.Is(err, ErrTransient) || attempt >= c.retry.MaxAttempts {
			return err
		}
		if err := c.sleep(ctx, c.retry.DelayBefore(attempt+1)); err != nil {
			return err
		}
	}
}
