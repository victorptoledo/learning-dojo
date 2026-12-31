package dojo_test

import (
	"testing"

	"dojo/shop"
	"dojo/shop/billing"
	"dojo/shop/orders"
)

// place places an order the test knows is valid.
func place(t *testing.T, s *shop.Shop, id, customer string, lines ...orders.Line) *orders.Order {
	t.Helper()
	order, err := s.Orders.Place(id, customer, lines...)
	if err != nil {
		t.Fatal(err)
	}
	return order
}

func wantStatus(t *testing.T, order *orders.Order, want orders.Status) {
	t.Helper()
	if order.Status != want {
		t.Errorf("order %s is %s, want %s", order.ID, order.Status, want)
	}
}

func TestAnOrderIsInvoicedAndThenPaid(t *testing.T) {
	s := shop.New()
	order := place(t, s, "o-1", "ada", orders.Line{SKU: "book", Quantity: 2, UnitPriceCents: 1000})
	want := billing.Invoice{ID: "INV-1", OrderID: "o-1", Customer: "ada", NetCents: 2000, VATCents: 400}
	if got, _ := s.Invoices.Find(order.InvoiceID); got != want {
		t.Errorf("invoice = %v, want %v", got, want)
	}
	wantStatus(t, order, orders.Invoiced)
	if err := s.Payments.RecordPayment("INV-1", 2400); err != nil {
		t.Error(err)
	}
	wantStatus(t, order, orders.Paid)
}
