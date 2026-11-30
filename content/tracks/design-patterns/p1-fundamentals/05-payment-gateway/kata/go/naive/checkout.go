package payments

// CheckoutService is naive: it delegates to a gateway now, but it kept its old counter and a
// handy constructor that wires the SDK itself, so it still knows the provider. The structure
// tests must catch it.
type CheckoutService struct {
	gateway  PaymentGateway
	payments int
}

// NewCheckoutService takes payments through gateway.
func NewCheckoutService(gateway PaymentGateway) *CheckoutService {
	return &CheckoutService{gateway: gateway}
}

// NewCheckoutServiceForClient wires the SDK with three attempts.
func NewCheckoutServiceForClient(client *LegacyPayClient) *CheckoutService {
	retrying, _ := NewRetryingGateway(NewLegacyPayAdapter(client), 3)
	return NewCheckoutService(retrying)
}

// Pay refuses amounts that are not positive, then delegates.
func (s *CheckoutService) Pay(payment Payment) (Receipt, error) {
	if payment.Cents <= 0 {
		return Receipt{}, ErrInvalidAmount
	}
	s.payments++
	return s.gateway.Charge(payment)
}
