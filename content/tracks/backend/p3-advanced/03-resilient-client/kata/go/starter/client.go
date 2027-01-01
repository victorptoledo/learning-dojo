package resilient

import (
	"context"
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
	panic("todo retry transient failures, with a delay before each new attempt")
}
