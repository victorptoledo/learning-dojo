package checkout

import (
	"context"
	"strings"
)

// The fakes live outside the process: a crash does not reset them. They are for one goroutine.

type reservation struct {
	sku      string
	quantity int
}

type FakeInventory struct {
	Stock              map[string]int
	CrashOnNextRelease bool
	reservations       map[string]reservation
}

func NewFakeInventory() *FakeInventory {
	return &FakeInventory{Stock: map[string]int{"BOOK": 100, "LAMP": 2}, reservations: map[string]reservation{}}
}

func (f *FakeInventory) Reserve(_ context.Context, sagaID, sku string, quantity int) error {
	if _, ok := f.reservations[sagaID]; ok {
		return nil
	}
	if f.Stock[sku] < quantity {
		return &StepFailedError{"out of stock"}
	}
	f.Stock[sku] -= quantity
	f.reservations[sagaID] = reservation{sku, quantity}
	return nil
}

func (f *FakeInventory) Release(_ context.Context, sagaID string) error {
	if f.CrashOnNextRelease {
		f.CrashOnNextRelease = false
		return ErrCrash
	}
	if held, ok := f.reservations[sagaID]; ok {
		f.Stock[held.sku] += held.quantity
		delete(f.reservations, sagaID)
	}
	return nil
}

type FakePayments struct {
	Charges  map[string]int64
	Refunded map[string]bool
	// Calls is how many times Charge was called.
	Calls                int
	DeclineNext          bool
	CrashAfterNextCharge bool
}

func NewFakePayments() *FakePayments {
	return &FakePayments{Charges: map[string]int64{}, Refunded: map[string]bool{}}
}

func (f *FakePayments) Charge(_ context.Context, sagaID string, cents int64) error {
	f.Calls++
	if _, ok := f.Charges[sagaID]; !ok {
		if f.DeclineNext {
			f.DeclineNext = false
			return &StepFailedError{"card declined"}
		}
		f.Charges[sagaID] = cents
	}
	if f.CrashAfterNextCharge {
		f.CrashAfterNextCharge = false
		return ErrCrash
	}
	return nil
}

func (f *FakePayments) Refund(_ context.Context, sagaID string) error {
	if _, ok := f.Charges[sagaID]; ok {
		f.Refunded[sagaID] = true
	}
	return nil
}

// CapturedCents is the money kept: every charge that was not refunded.
func (f *FakePayments) CapturedCents() int64 {
	var sum int64
	for sagaID, cents := range f.Charges {
		if !f.Refunded[sagaID] {
			sum += cents
		}
	}
	return sum
}

// FakeShipping cannot deliver to Atlantis.
type FakeShipping struct {
	// Scheduled has the addresses, by the id of the saga.
	Scheduled map[string]string
}

func NewFakeShipping() *FakeShipping { return &FakeShipping{Scheduled: map[string]string{}} }

func (f *FakeShipping) Schedule(_ context.Context, sagaID, address string) error {
	if strings.Contains(address, "Atlantis") {
		return &StepFailedError{"undeliverable"}
	}
	if _, ok := f.Scheduled[sagaID]; !ok {
		f.Scheduled[sagaID] = address
	}
	return nil
}
