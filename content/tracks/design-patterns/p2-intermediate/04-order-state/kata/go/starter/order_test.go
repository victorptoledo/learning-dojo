// Characterisation tests: they pin today's behaviour, so they pass before and after the
// refactoring. Keep them green while you move the code.
package orders_test

import (
	"testing"

	"dojo/orders"
)

func must(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}

func TestTheHappyPathGoesFromCreatedToDelivered(t *testing.T) {
	order := orders.NewOrder("o-1", 1250)
	if got := order.Describe(); got != "o-1: created" {
		t.Errorf("got %q", got)
	}
	must(t, order.Pay())
	if got := order.Describe(); got != "o-1: paid 12.50" {
		t.Errorf("got %q", got)
	}
	must(t, order.Ship("TRK-9"))
	if order.Status() != "SHIPPED" {
		t.Errorf("Status() = %q", order.Status())
	}
	must(t, order.Deliver())
	if got := order.Describe(); got != "o-1: delivered with TRK-9" {
		t.Errorf("got %q", got)
	}
}

func TestCancellingAPaidOrderRefundsIt(t *testing.T) {
	order := orders.NewOrder("o-2", 990)
	must(t, order.Pay())
	must(t, order.Cancel("changed my mind"))
	if got := order.Describe(); got != "o-2: cancelled (changed my mind), refunded 9.90" {
		t.Errorf("got %q", got)
	}
}

func TestIllegalTransitionsAreRefused(t *testing.T) {
	err := orders.NewOrder("o-3", 100).Ship("TRK")
	if err == nil || err.Error() != "cannot ship an order that is created" {
		t.Errorf("got %v", err)
	}
}
