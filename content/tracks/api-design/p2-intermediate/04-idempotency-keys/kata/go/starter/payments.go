package payments

import (
	"errors"
	"fmt"
	"sync"
	"sync/atomic"
	"time"
)

// PaymentRequest is the body of POST /payments.
type PaymentRequest struct {
	Account     string `json:"account"`
	AmountCents int64  `json:"amountCents"`
}

// RefundRequest is the body of POST /refunds.
type RefundRequest struct {
	PaymentID   string `json:"paymentId"`
	AmountCents int64  `json:"amountCents"`
}

// Reply is what an endpoint answers. A 5xx status means that nothing was done.
type Reply struct {
	Status  int
	Headers map[string]string
	Body    any
}

// ErrKeyMissing is a request without an Idempotency-Key header, or with a blank one: 400.
var ErrKeyMissing = errors.New("this operation needs an Idempotency-Key header")

// KeyReusedError is a key that was already used for a different request: 422.
type KeyReusedError struct{ Key string }

func (e KeyReusedError) Error() string {
	return "idempotency key " + e.Key + " was already used for a different request"
}

// InProgressError is a key whose first request has not finished yet: 409.
type InProgressError struct{ Key string }

func (e InProgressError) Error() string {
	return "a request with idempotency key " + e.Key + " is still being processed"
}

var (
	ErrCardDeclined       = errors.New("card declined")
	ErrGatewayUnavailable = errors.New("the card processor did not answer")
)

// Ticker is the current time, which the tests can move forward.
type Ticker struct {
	mu  sync.Mutex
	now time.Time
}

func NewTicker() *Ticker { return &Ticker{now: time.Date(2026, time.June, 1, 9, 0, 0, 0, time.UTC)} }

func (t *Ticker) Now() time.Time {
	t.mu.Lock()
	defer t.mu.Unlock()
	return t.now
}

func (t *Ticker) Advance(duration time.Duration) {
	t.mu.Lock()
	defer t.mu.Unlock()
	t.now = t.now.Add(duration)
}

// Gateway is the card processor. Every successful or declined charge moves money (or at least
// costs a fee), so the tests count them. Amounts ending in 13 are declined. It is slow, and tests
// can make the next call fail as if the network dropped.
type Gateway struct {
	charges, refunds atomic.Int64
	failNext         atomic.Bool
}

func (g *Gateway) Charges() int64 { return g.charges.Load() }
func (g *Gateway) Refunds() int64 { return g.refunds.Load() }

// FailNextCharge makes the next charge fail with ErrGatewayUnavailable without charging.
func (g *Gateway) FailNextCharge() { g.failNext.Store(true) }

// Charge charges the account and returns the charge ID.
func (g *Gateway) Charge(account string, amountCents int64) (string, error) {
	time.Sleep(40 * time.Millisecond)
	if g.failNext.Swap(false) {
		return "", ErrGatewayUnavailable
	}
	number := g.charges.Add(1)
	if amountCents%100 == 13 {
		return "", fmt.Errorf("%w for %s", ErrCardDeclined, account)
	}
	return fmt.Sprintf("ch_%d", number), nil
}

// Refund refunds part or all of a charge and returns the refund ID.
func (g *Gateway) Refund(paymentID string, amountCents int64) (string, error) {
	time.Sleep(40 * time.Millisecond)
	return fmt.Sprintf("re_%d", g.refunds.Add(1)), nil
}
