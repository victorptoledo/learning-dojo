package statements

import (
	"context"
	"errors"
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
	if from == to {
		return RateQuote{Rate: One}, nil
	}
	pair := from + ":" + to
	rate, err := r.fetch(ctx, from, to)
	if err == nil {
		r.store.SaveRate(pair, rate)
		return RateQuote{Rate: rate}, nil
	}
	if !isTransient(err) && !errors.Is(err, ErrCircuitOpen) {
		return RateQuote{}, err
	}
	if last, ok := r.store.LastRate(pair); ok {
		return RateQuote{Rate: last, Stale: true}, nil
	}
	return RateQuote{}, ratesUnavailable(r.breaker.OpenFor)
}

// fetch retries timeouts; an open circuit or an unknown currency ends it at once.
func (r *ResilientRates) fetch(ctx context.Context, from, to string) (Rate, error) {
	for attempt := 1; ; {
		rate, err := r.breaker.Call(func() (Rate, error) { return r.provider.Rate(ctx, from, to) })
		if !isTransient(err) || attempt == r.retry.MaxAttempts {
			return rate, err
		}
		attempt++
		if err := r.sleep(ctx, r.retry.DelayBefore(attempt)); err != nil {
			return 0, err
		}
	}
}

func isTransient(err error) bool {
	_, ok := errors.AsType[*TransientError](err)
	return ok
}
