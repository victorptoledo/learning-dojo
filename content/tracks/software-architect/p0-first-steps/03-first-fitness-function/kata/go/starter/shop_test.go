package dojo_test

import (
	"slices"
	"testing"

	"dojo/shop"
	"dojo/shop/domain"
	"dojo/shop/infra"
)

// newOrder builds an order the test knows is valid.
func newOrder(t *testing.T, id, currency string, lines ...domain.OrderLine) domain.Order {
	t.Helper()
	order, err := domain.NewOrder(id, currency, lines...)
	if err != nil {
		t.Fatal(err)
	}
	return order
}

func TestAnOrderInDollarsIsStoredInEuros(t *testing.T) {
	table := &infra.OrderTable{}
	order := newOrder(t, "o-1", "USD", domain.OrderLine{SKU: "book", Quantity: 2, UnitPriceCents: 1000})
	if euros, err := shop.PlaceOrder(table).Place(order); err != nil || euros != 1840 {
		t.Errorf("Place = %d, %v; want 1840", euros, err)
	}
	if want := []infra.OrderRow{{ID: "o-1", LineCount: 1, TotalEuroCents: 1840}}; !slices.Equal(table.All(), want) {
		t.Errorf("rows = %v, want %v", table.All(), want)
	}
}
