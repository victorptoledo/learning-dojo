package payments

// CheckoutService takes payments at checkout through whatever gateway it is given.
type CheckoutService struct {
	gateway PaymentGateway
}

// NewCheckoutService takes payments through gateway.
func NewCheckoutService(gateway PaymentGateway) *CheckoutService {
	return &CheckoutService{gateway: gateway}
}

// Pay refuses amounts that are not positive, then delegates.
func (s *CheckoutService) Pay(payment Payment) (Receipt, error) {
	if payment.Cents <= 0 {
		return Receipt{}, ErrInvalidAmount
	}
	return s.gateway.Charge(payment)
}
