package statements

import (
	"context"
)

// ResilientRates asks the rates service, and survives it.
type ResilientRates struct {
	provider RateProvider
	retry    RetryPolicy
	breaker  *CircuitBreaker
	sleep    Sleep
	store    *Store
}

// Rate returns the current rate, or the last known one while the service cannot answer.
func (r *ResilientRates) Rate(ctx context.Context, from, to string) (RateQuote, error) {
	panic("todo retry through the breaker, and fall back on the last known rate")
}
