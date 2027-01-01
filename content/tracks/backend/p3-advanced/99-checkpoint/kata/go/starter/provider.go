package statements

import (
	"context"
	"fmt"
	"sync"
)

// RateProvider is the exchange-rates service, a remote dependency.
type RateProvider interface {
	// Rate returns how many "to" one "from" buys. The error is a *TransientError or an
	// *UnknownCurrencyError.
	Rate(ctx context.Context, from, to string) (Rate, error)
}

// TransientError is a failure worth retrying: a timeout, a dropped connection, a 503.
type TransientError struct {
	Message string
}

func (e *TransientError) Error() string { return e.Message }

// UnknownCurrencyError says that the service does not know this pair: the request is wrong, and
// retrying will not help.
type UnknownCurrencyError struct {
	From, To string
}

func (e *UnknownCurrencyError) Error() string {
	return fmt.Sprintf("no rate from %s to %s", e.From, e.To)
}

// FakeRates has fixed rates, and it can be told to time out or go down.
type FakeRates struct {
	mu           sync.Mutex
	rates        map[string]Rate
	failuresLeft int
	down         bool
	calls        int
}

func NewFakeRates() *FakeRates {
	return &FakeRates{rates: map[string]Rate{"USD:EUR": 913_700, "USD:GBP": 785_400, "EUR:USD": 1_094_500}}
}

func (f *FakeRates) Rate(_ context.Context, from, to string) (Rate, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.calls++
	if f.down {
		return 0, &TransientError{"rates service unavailable"}
	}
	if f.failuresLeft > 0 {
		f.failuresLeft--
		return 0, &TransientError{"rates service timed out"}
	}
	rate, ok := f.rates[from+":"+to]
	if !ok {
		return 0, &UnknownCurrencyError{from, to}
	}
	return rate, nil
}

// FailNext makes this many calls time out.
func (f *FakeRates) FailNext(times int) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.failuresLeft = times
}

// SetDown makes every call fail until SetDown(false).
func (f *FakeRates) SetDown(down bool) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.down = down
}

// Calls is how many times the service was called.
func (f *FakeRates) Calls() int {
	f.mu.Lock()
	defer f.mu.Unlock()
	return f.calls
}
