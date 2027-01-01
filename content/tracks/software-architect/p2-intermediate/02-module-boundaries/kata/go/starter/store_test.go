package dojo_test

import (
	"testing"

	"dojo/store"
	"dojo/store/catalog/rows"
	"dojo/store/orders"
)

func wantPlaced(t *testing.T, s *store.Store, orderID string, quantities map[string]int, want orders.Confirmation) {
	t.Helper()
	want.OrderID = orderID
	if got, err := s.Orders.Place(orderID, quantities); err != nil || got != want {
		t.Errorf("Place(%v) = %v, %v; want %v", quantities, got, err, want)
	}
}

func TestALightOrderGoesAsALetter(t *testing.T) {
	s := store.New(rows.Product{SKU: "pen", Title: "Pen", PriceCents: 150, WeightGrams: 20, SupplierCode: "S-1"})
	wantPlaced(t, s, "o-1", map[string]int{"pen": 3}, orders.Confirmation{GoodsCents: 450, Carrier: "letter", ShippingCents: 450})
}
