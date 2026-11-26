package payments

import "fmt"

// CheckoutService takes payments at checkout. It speaks the SDK's language directly, and
// retries and counting are tangled into the same method, so none of it can be reused or
// reordered.
type CheckoutService struct {
	client    *LegacyPayClient
	successes int
	failures  int
}

// NewCheckoutService takes payments through client.
func NewCheckoutService(client *LegacyPayClient) *CheckoutService {
	return &CheckoutService{client: client}
}

// Pay takes payment.
func (s *CheckoutService) Pay(payment Payment) (Receipt, error) {
	if payment.Cents <= 0 {
		return Receipt{}, ErrInvalidAmount
	}
	amount := fmt.Sprintf("%d.%02d", payment.Cents/100, payment.Cents%100)
	for attempt := 1; attempt <= 3; attempt++ {
		status := s.client.Submit(payment.Account, amount, payment.Currency)
		if status == StatusOK {
			s.successes++
			return Receipt{Reference: s.client.LastReference(), Cents: payment.Cents}, nil
		}
		if status == StatusDeclined {
			s.failures++
			return Receipt{}, fmt.Errorf("declined: %s: %w", payment.Account, ErrDeclined)
		}
	}
	s.failures++
	return Receipt{}, fmt.Errorf("provider busy: %w", ErrUnavailable)
}

// Successes counts the payments taken.
func (s *CheckoutService) Successes() int { return s.successes }

// Failures counts the payments that failed.
func (s *CheckoutService) Failures() int { return s.failures }
