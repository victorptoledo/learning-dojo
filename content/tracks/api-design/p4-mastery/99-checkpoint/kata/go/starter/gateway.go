package billing

import (
	"errors"
	"fmt"
	"sync/atomic"
	"time"
)

var ErrGatewayUnavailable = errors.New("the card processor did not answer within 10 s")

// PaymentGateway is the card processor. Written for you. It is slow, and every charge moves money,
// so the tests count them. They can make the next call fail, and then nothing is charged.
type PaymentGateway struct {
	charges   atomic.Int64
	failNext  atomic.Bool
	breakNext atomic.Bool
}

// Charge charges the amount and returns the charge ID.
func (g *PaymentGateway) Charge(invoice Invoice, amountCents int64) (string, error) {
	time.Sleep(20 * time.Millisecond)
	if g.failNext.Swap(false) {
		return "", ErrGatewayUnavailable
	}
	if g.breakNext.Swap(false) {
		const address = "postgres://10.0.3.7:5432/payments user=billing_rw"
		return "", fmt.Errorf("connection pool exhausted: %s (invoice %d)", address, invoice.ID)
	}
	return fmt.Sprintf("ch_%d", g.charges.Add(1)), nil
}

func (g *PaymentGateway) Charges() int64 { return g.charges.Load() }

// FailNext makes the next charge fail with ErrGatewayUnavailable, as if the provider were down.
func (g *PaymentGateway) FailNext() { g.failNext.Store(true) }

// BreakNext makes the next charge fail as if our own payments database had a bug.
func (g *PaymentGateway) BreakNext() { g.breakNext.Store(true) }
