package payments

// PaymentGateway is what checkout needs from a payment provider, in our own terms. Errors
// wrap ErrDeclined or ErrUnavailable.
type PaymentGateway interface {
	Charge(payment Payment) (Receipt, error)
}

// GatewayFunc lets a plain function be a PaymentGateway.
type GatewayFunc func(payment Payment) (Receipt, error)

// Charge calls f.
func (f GatewayFunc) Charge(payment Payment) (Receipt, error) {
	return f(payment)
}
