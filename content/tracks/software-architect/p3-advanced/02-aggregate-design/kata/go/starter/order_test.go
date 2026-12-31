package dojo_test

import (
	"slices"
	"testing"

	"dojo/orders"
)

func newOrder(t *testing.T) *orders.Order {
	t.Helper()
	order, err := orders.NewOrder("o-1", "c-1", "EUR")
	if err != nil {
		t.Fatal(err)
	}
	return order
}

func money(t *testing.T, cents int64, currency string) orders.Money {
	t.Helper()
	amount, err := orders.NewMoney(cents, currency)
	if err != nil {
		t.Fatal(err)
	}
	return amount
}

func addLine(t *testing.T, order *orders.Order, sku string, quantity int, cents int64) {
	t.Helper()
	if err := order.AddLine(sku, quantity, money(t, cents, "EUR")); err != nil {
		t.Fatalf("AddLine(%s, %d, %d) = %v", sku, quantity, cents, err)
	}
}

func wantError(t *testing.T, err error, message string) {
	t.Helper()
	if err == nil || message != "" && err.Error() != message {
		t.Errorf("error = %v, want %q", err, message)
	}
}

func wantEvents(t *testing.T, got []orders.DomainEvent, want ...orders.DomainEvent) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("events = %v, want %v", got, want)
	}
}

func TestASubmittedOrderRecordsAnEventAndAcceptsNoMoreLines(t *testing.T) {
	order := newOrder(t)
	addLine(t, order, "pen", 2, 150)
	addLine(t, order, "pen", 1, 150)
	if err := order.Submit(); err != nil {
		t.Fatal(err)
	}
	total := money(t, 450, "EUR")
	if order.Total() != total {
		t.Errorf("Total() = %v, want %v", order.Total(), total)
	}
	wantEvents(t, order.PullEvents(), orders.OrderSubmitted{OrderID: "o-1", CustomerID: "c-1", Total: total})
	wantError(t, order.AddLine("ink", 1, money(t, 400, "EUR")), "order is submitted")
}
