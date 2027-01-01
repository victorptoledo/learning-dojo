package payments

import (
	"fmt"
	"sync/atomic"
	"time"
)

// PaymentGateway is the card processor. Every charge moves real money.
type PaymentGateway interface {
	// Charge charges the account and returns the charge id, or a *DeclinedError. It takes no
	// context on purpose: a charge must not be abandoned halfway.
	Charge(account string, amountCents int64) (string, error)
}

// FakeGateway counts charges, declines amounts that end in 13, and is slow.
type FakeGateway struct {
	charges atomic.Int64
}

// Charges is how many times Charge was called.
func (g *FakeGateway) Charges() int64 { return g.charges.Load() }

func (g *FakeGateway) Charge(account string, amountCents int64) (string, error) {
	time.Sleep(50 * time.Millisecond)
	number := g.charges.Add(1)
	if amountCents%100 == 13 {
		return "", &DeclinedError{"card declined for " + account}
	}
	return fmt.Sprintf("ch_%d", number), nil
}
