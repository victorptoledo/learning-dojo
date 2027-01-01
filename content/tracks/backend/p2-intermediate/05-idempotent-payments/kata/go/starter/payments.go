package payments

import (
	"errors"
	"fmt"
)

// PaymentRequest is the body of POST /payments.
type PaymentRequest struct {
	Account     string `json:"account"`
	AmountCents int64  `json:"amountCents"`
}

// Fingerprint is equal for two requests that are "the same".
func (r PaymentRequest) Fingerprint() string {
	return fmt.Sprintf("%s:%d", r.Account, r.AmountCents)
}

// Payment is a charge that went through.
type Payment struct {
	ID          int64  `json:"id"`
	Account     string `json:"account"`
	AmountCents int64  `json:"amountCents"`
	ChargeID    string `json:"chargeId"`
}

// Outcome is the payment, and whether it was made by an earlier request.
type Outcome struct {
	Payment  Payment
	Replayed bool
}

var (
	// ErrInProgress: 409.
	ErrInProgress = errors.New("a request with this Idempotency-Key is still in progress")
	// ErrKeyReused: 422.
	ErrKeyReused = errors.New("this Idempotency-Key was used for a different request")
)

// DeclinedError is what the gateway returns for a card that is declined: 402.
type DeclinedError struct {
	Message string
}

func (e *DeclinedError) Error() string { return e.Message }
