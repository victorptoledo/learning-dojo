package dojo_test

import (
	"errors"
	"fmt"
	"slices"
	"testing"

	"dojo/shop"
	"dojo/shop/billing"
	"dojo/shop/billing/payments"
	"dojo/shop/orders"
)

var pen = orders.Line{SKU: "pen", Quantity: 1, UnitPriceCents: 500}

func TestInvoicesAreNumberedAndTaxedHalfUp(t *testing.T) {
	invoices := &billing.InvoiceService{}
	for i, c := range []struct{ net, vat int64 }{{1002, 200}, {1003, 201}, {1, 0}} {
		got := invoices.Invoice(billing.InvoiceRequest{OrderID: "a", Customer: "x", NetCents: c.net})
		want := billing.Invoice{ID: fmt.Sprint("INV-", i+1), OrderID: "a", Customer: "x", NetCents: c.net, VATCents: c.vat}
		if got != want {
			t.Errorf("Invoice = %v, want %v", got, want)
		}
	}
	if len(invoices.All()) != 3 {
		t.Errorf("All = %v, want 3 invoices", invoices.All())
	}
}

func TestPlacingAnOrderInvoicesTheSumOfItsLines(t *testing.T) {
	s := shop.New()
	order := place(t, s, "o-1", "ada",
		orders.Line{SKU: "pen", Quantity: 3, UnitPriceCents: 150}, orders.Line{SKU: "ink", Quantity: 2, UnitPriceCents: 275})
	wantStatus(t, order, orders.Invoiced)
	want := []billing.Invoice{{ID: "INV-1", OrderID: "o-1", Customer: "ada", NetCents: 1000, VATCents: 200}}
	if order.InvoiceID != "INV-1" || !slices.Equal(s.Invoices.All(), want) {
		t.Errorf("invoice %s, invoices %v; want %v", order.InvoiceID, s.Invoices.All(), want)
	}
}

func TestAFullPaymentMarksItsOwnOrderPaid(t *testing.T) {
	s := shop.New()
	first := place(t, s, "o-1", "ada", pen)
	second := place(t, s, "o-2", "bob", orders.Line{SKU: "map", Quantity: 1, UnitPriceCents: 800})
	if err := s.Payments.RecordPayment("INV-2", 960); err != nil {
		t.Error(err)
	}
	wantStatus(t, first, orders.Invoiced)
	wantStatus(t, second, orders.Paid)
	if stored, _ := s.OrderRepository.Find("o-2"); stored != second {
		t.Error("the repository should hold the paid order")
	}
}

func TestAWrongAmountIsRejectedAndChangesNothing(t *testing.T) {
	s := shop.New()
	order := place(t, s, "o-1", "ada", pen)
	if err := s.Payments.RecordPayment("INV-1", 500); err == nil {
		t.Error("a wrong amount should be an error")
	}
	wantStatus(t, order, orders.Invoiced)
	if err := s.Payments.RecordPayment("INV-1", 600); err != nil {
		t.Error(err)
	}
	wantStatus(t, order, orders.Paid)
}

func TestUnknownAndRepeatedPaymentsAreRejected(t *testing.T) {
	s := shop.New()
	place(t, s, "o-1", "ada", pen)
	if err := s.Payments.RecordPayment("INV-9", 600); err == nil {
		t.Error("an unknown invoice should be an error")
	}
	if err := s.Payments.RecordPayment("INV-1", 600); err != nil {
		t.Error(err)
	}
	if err := s.Payments.RecordPayment("INV-1", 600); !errors.Is(err, payments.ErrAlreadyPaid) {
		t.Errorf("a second payment returned %v, want ErrAlreadyPaid", err)
	}
}

func TestADuplicateOrderIsRejectedBeforeInvoicing(t *testing.T) {
	s := shop.New()
	place(t, s, "o-1", "ada", pen)
	if _, err := s.Orders.Place("o-1", "ada", pen); err == nil {
		t.Error("a duplicate order should be an error")
	}
	if got := len(s.Invoices.All()); got != 1 {
		t.Errorf("%d invoices, want 1", got)
	}
}
