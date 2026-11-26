package payments

import "fmt"

// LegacySDK is the part of LegacyPayClient the adapter uses. Accepting an interface lets
// tests pass a fake SDK.
type LegacySDK interface {
	Submit(account, amount, currencyCode string) int
	LastReference() string
}

// LegacyPayAdapter makes the 2011 SDK look like a PaymentGateway. It is the only type that
// knows the SDK.
type LegacyPayAdapter struct {
	client LegacySDK
}

// NewLegacyPayAdapter adapts client.
func NewLegacyPayAdapter(client LegacySDK) *LegacyPayAdapter {
	return &LegacyPayAdapter{client: client}
}

// Charge sends payment through the SDK and translates its status code.
func (a *LegacyPayAdapter) Charge(payment Payment) (Receipt, error) {
	amount := fmt.Sprintf("%d.%02d", payment.Cents/100, payment.Cents%100)
	switch status := a.client.Submit(payment.Account, amount, payment.Currency); status {
	case StatusOK:
		return Receipt{Reference: a.client.LastReference(), Cents: payment.Cents}, nil
	case StatusDeclined:
		return Receipt{}, fmt.Errorf("declined: %s: %w", payment.Account, ErrDeclined)
	case StatusBusy:
		return Receipt{}, fmt.Errorf("provider busy: %w", ErrUnavailable)
	default:
		return Receipt{}, fmt.Errorf("unknown provider status %d: %w", status, ErrUnavailable)
	}
}
