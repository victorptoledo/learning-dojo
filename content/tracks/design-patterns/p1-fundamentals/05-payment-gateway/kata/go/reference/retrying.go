package payments

import (
	"errors"
	"fmt"
)

// RetryingGateway is a decorator: it tries again when the provider is unavailable, never when
// it declines.
type RetryingGateway struct {
	inner       PaymentGateway
	maxAttempts int
}

// NewRetryingGateway wraps inner; maxAttempts must be at least 1.
func NewRetryingGateway(inner PaymentGateway, maxAttempts int) (*RetryingGateway, error) {
	if maxAttempts < 1 {
		return nil, fmt.Errorf("at least one attempt, got %d", maxAttempts)
	}
	return &RetryingGateway{inner: inner, maxAttempts: maxAttempts}, nil
}

// Charge tries up to maxAttempts times while the provider is unavailable.
func (g *RetryingGateway) Charge(payment Payment) (Receipt, error) {
	var err error
	for range g.maxAttempts {
		var receipt Receipt
		receipt, err = g.inner.Charge(payment)
		if !errors.Is(err, ErrUnavailable) {
			return receipt, err
		}
	}
	return Receipt{}, err
}
