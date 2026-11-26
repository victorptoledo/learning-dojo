// Package payments takes payments at the shop's checkout.
package payments

import "errors"

// Payment is a payment to take: the customer's account, the amount in cents and the ISO
// currency.
type Payment struct {
	Account  string
	Cents    int64
	Currency string
}

// Receipt is proof of an accepted payment: the provider's reference and the amount in cents.
type Receipt struct {
	Reference string
	Cents     int64
}

var (
	// ErrDeclined means the provider refused the payment. Trying again will not help.
	ErrDeclined = errors.New("payment declined")
	// ErrUnavailable means the provider could not take the payment right now. Trying again
	// may work.
	ErrUnavailable = errors.New("gateway unavailable")
	// ErrInvalidAmount means the amount is zero or negative.
	ErrInvalidAmount = errors.New("amount must be positive")
)
