package dojo_test

import (
	"slices"
	"testing"

	"dojo/shop/billing"
	"dojo/shop/billing/payments"
)

func shopComponents(t *testing.T) map[string][]string {
	t.Helper()
	components := gradingComponents(gradingScan("dojo/shop"), "dojo/shop")
	if _, ok := components["dojo/shop/billing"]; !ok {
		t.Fatal("the scan found no billing package")
	}
	return components
}

func TestStructureBillingUsesNothingInOrders(t *testing.T) {
	if components := shopComponents(t); slices.Contains(components["dojo/shop/billing"], "dojo/shop/orders") {
		t.Errorf("billing still uses orders: %v", components)
	}
}

func TestOrdersStillUseBilling(t *testing.T) {
	if !slices.Contains(shopComponents(t)["dojo/shop/orders"], "dojo/shop/billing") {
		t.Error("keep the direction orders -> billing")
	}
}

func TestStructureNoComponentReachesItself(t *testing.T) {
	components := shopComponents(t)
	for start, uses := range components {
		seen, todo := map[string]bool{}, slices.Clone(uses)
		for len(todo) > 0 {
			next := todo[0]
			todo = todo[1:]
			if next == start {
				t.Fatalf("component cycle through %s: %v", start, components)
			}
			if !seen[next] {
				seen[next] = true
				todo = append(todo, components[next]...)
			}
		}
	}
}

type listener struct{ told []string }

func (l *listener) InvoicePaid(orderID string) error {
	l.told = append(l.told, orderID)
	return nil
}

func TestBillingWorksWithAnyListener(t *testing.T) {
	invoices, heard := &billing.InvoiceService{}, &listener{}
	var port payments.Listener = heard
	invoices.Invoice(billing.InvoiceRequest{OrderID: "o-9", Customer: "bob", NetCents: 1000})
	if err := payments.NewService(invoices, port).RecordPayment("INV-1", 1200); err != nil {
		t.Error(err)
	}
	if !slices.Equal(heard.told, []string{"o-9"}) {
		t.Errorf("told %v, want o-9", heard.told)
	}
}
