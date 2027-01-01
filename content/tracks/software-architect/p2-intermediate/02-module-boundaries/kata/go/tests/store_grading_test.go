package dojo_test

import (
	"slices"
	"strings"
	"testing"

	"dojo/store"
	"dojo/store/catalog"
	"dojo/store/catalog/rows"
	"dojo/store/orders"
	"dojo/store/shipping"
)

func newStore() *store.Store {
	return store.New(
		rows.Product{SKU: "pen", Title: "Pen", PriceCents: 150, WeightGrams: 20, SupplierCode: "S-1"},
		rows.Product{SKU: "lamp", Title: "Desk lamp", PriceCents: 3500, WeightGrams: 1900, SupplierCode: "S-2"},
		rows.Product{SKU: "desk", Title: "Desk", PriceCents: 25_000, WeightGrams: 19_000, SupplierCode: "S-3"})
}

func TestStructureTheStoreKeepsItsBoundaries(t *testing.T) {
	graph := gradingScan("dojo/store")
	if graph["dojo/store/orders/placing"] == nil {
		t.Fatal("the scan found no package dojo/store/orders/placing")
	}
	for pkg, uses := range graph {
		here := gradingComponentOf(pkg, "dojo/store")
		if here == "dojo/store" {
			continue
		}
		for _, used := range uses {
			there := gradingComponentOf(used, "dojo/store")
			private := strings.HasPrefix(used, "dojo/store/") && used != there
			if private && (here != there || pkg == here) {
				t.Errorf("%s -> %s", pkg, used)
			}
		}
	}
}

func TestTheCatalogPublishesViews(t *testing.T) {
	s := newStore()
	want := catalog.ProductView{SKU: "lamp", Name: "Desk lamp", PriceCents: 3500, WeightGrams: 1900}
	if got, ok := s.Catalog.Product("lamp"); !ok || got != want {
		t.Errorf("Product(lamp) = %v, %v; want %v", got, ok, want)
	}
	if got, ok := s.Catalog.Product("nope"); ok {
		t.Errorf("Product(nope) = %v, want none", got)
	}
}

func TestShippingWorksThroughItsAPIAlone(t *testing.T) {
	var api shipping.Shipping = newStore().Shipping
	for i, c := range []struct {
		grams   int
		carrier string
		cents   int64
	}{{2000, "letter", 450}, {2001, "parcel", 900}, {20_000, "parcel", 900}, {20_001, "freight", 4000}} {
		want := shipping.Shipment{OrderID: "x", Carrier: c.carrier, CostCents: c.cents}
		if got := api.Ship("x", c.grams); got != want {
			t.Errorf("Ship(%d g) = %v, want %v", c.grams, got, want)
		}
		if len(api.Shipments()) != i+1 {
			t.Errorf("%d shipments, want %d", len(api.Shipments()), i+1)
		}
	}
}

func TestOrdersAddUpGoodsAndWeight(t *testing.T) {
	s := newStore()
	wantPlaced(t, s, "o-1", map[string]int{"pen": 10, "lamp": 1}, orders.Confirmation{GoodsCents: 5000, Carrier: "parcel", ShippingCents: 900})
	want := []shipping.Shipment{{OrderID: "o-1", Carrier: "parcel", CostCents: 900}}
	if got := s.Shipping.Shipments(); !slices.Equal(got, want) {
		t.Errorf("shipments = %v, want %v", got, want)
	}
	wantPlaced(t, s, "o-2", map[string]int{"desk": 2}, orders.Confirmation{GoodsCents: 50_000, Carrier: "freight", ShippingCents: 4000})
}

func TestBadOrdersShipNothing(t *testing.T) {
	s := newStore()
	if _, err := s.Orders.Place("o-3", map[string]int{"pen": 1, "nope": 1}); err == nil || err.Error() != "unknown sku nope" {
		t.Errorf("an unknown sku returned %v", err)
	}
	if _, err := s.Orders.Place("o-4", map[string]int{"pen": 0}); err == nil {
		t.Error("a zero quantity should be an error")
	}
	if got := s.Shipping.Shipments(); len(got) != 0 {
		t.Errorf("shipments = %v, want none", got)
	}
}
