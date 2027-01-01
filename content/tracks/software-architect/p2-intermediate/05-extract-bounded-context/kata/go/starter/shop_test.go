package dojo_test

import (
	"testing"

	"dojo/shop"
	"dojo/shop/catalog"
	"dojo/shop/sales"
)

func wantStock(t *testing.T, s *shop.Shop, sku string, want int) {
	t.Helper()
	if got, err := s.Warehouse.Stock(sku); err != nil || got != want {
		t.Errorf("Stock(%s) = %d, %v; want %d", sku, got, err, want)
	}
}

func TestAnOrderTakesStockFromTheWarehouse(t *testing.T) {
	s := shop.New(&catalog.Product{
		SKU: "mug", Name: "Mug", Description: "A mug", PriceCents: 800, WeightGrams: 350, BinLocation: "A-1", StockOnHand: 5,
	})
	want := sales.Order{OrderID: "o-1", SKU: "mug", Quantity: 2, TotalCents: 1600}
	if got, err := s.Sales.PlaceOrder("o-1", "mug", 2); err != nil || got != want {
		t.Errorf("PlaceOrder = %v, %v; want %v", got, err, want)
	}
	wantStock(t, s, "mug", 3)
}
