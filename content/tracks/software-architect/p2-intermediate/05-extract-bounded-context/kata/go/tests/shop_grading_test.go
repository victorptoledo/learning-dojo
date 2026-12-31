package dojo_test

import (
	"fmt"
	"slices"
	"testing"

	"dojo/shop"
	"dojo/shop/catalog"
	"dojo/shop/sales"
	"dojo/shop/warehouse"
)

func newShop() *shop.Shop {
	return shop.New(
		&catalog.Product{SKU: "mug", Name: "Mug", Description: "A mug", PriceCents: 800, WeightGrams: 350, BinLocation: "A-1", StockOnHand: 5},
		&catalog.Product{SKU: "vase", Name: "Vase", Description: "Old vase", PriceCents: 3000, Discontinued: true, WeightGrams: 900, BinLocation: "B-7", StockOnHand: 4})
}

func wantError(t *testing.T, err error, message string) {
	t.Helper()
	if err == nil || message != "" && err.Error() != message {
		t.Errorf("error = %v, want %q", err, message)
	}
}

func TestQuotesAndRepricingStayInSales(t *testing.T) {
	s := newShop()
	for _, price := range []int64{800, 900} {
		if err := s.Sales.Reprice("mug", price); err != nil {
			t.Fatal(err)
		}
		want := sales.Quote{SKU: "mug", Quantity: 3, TotalCents: 3 * price}
		if got, err := s.Sales.Quote("mug", 3); err != nil || got != want {
			t.Errorf("Quote = %v, %v; want %v", got, err, want)
		}
	}
	wantStock(t, s, "mug", 5)
	_, err := s.Sales.Quote("nope", 1)
	wantError(t, err, "")
	wantError(t, s.Sales.Reprice("nope", 1), "")
}

func TestTheLegacyProductsAreSplitIntoBothContexts(t *testing.T) {
	s := newShop()
	for sku, bin := range map[string]string{"mug": "A-1", "vase": "B-7"} {
		if got, err := s.Warehouse.PickLocation(sku); err != nil || got != bin {
			t.Errorf("PickLocation(%s) = %q, %v; want %q", sku, got, err, bin)
		}
	}
	wantStock(t, s, "vase", 4)
}

func TestAnOrderReservesStock(t *testing.T) {
	s := newShop()
	want := sales.Order{OrderID: "o-1", SKU: "mug", Quantity: 5, TotalCents: 4000}
	if got, err := s.Sales.PlaceOrder("o-1", "mug", 5); err != nil || got != want {
		t.Errorf("PlaceOrder = %v, %v; want %v", got, err, want)
	}
	wantStock(t, s, "mug", 0)
	_, err := s.Sales.PlaceOrder("o-2", "mug", 1)
	wantError(t, err, "out of stock: mug")
}

func TestReceivingRaisesStock(t *testing.T) {
	s := newShop()
	if err := s.Warehouse.Receive("mug", 10); err != nil {
		t.Fatal(err)
	}
	wantStock(t, s, "mug", 15)
	wantError(t, s.Warehouse.Receive("mug", 0), "")
	wantError(t, s.Warehouse.Receive("nope", 1), "")
}

func TestBadOrdersTouchNoStock(t *testing.T) {
	s := newShop()
	_, err := s.Sales.PlaceOrder("o-3", "vase", 1)
	wantError(t, err, "not for sale: vase")
	_, err = s.Sales.PlaceOrder("o-4", "nope", 1)
	wantError(t, err, "")
	_, err = s.Sales.PlaceOrder("o-5", "mug", 0)
	wantError(t, err, "")
	wantStock(t, s, "vase", 4)
	wantStock(t, s, "mug", 5)
}

type fakeStock struct{ asked []string }

func (f *fakeStock) Reserve(sku string, quantity int) bool {
	f.asked = append(f.asked, fmt.Sprintf("%s x%d", sku, quantity))
	return true
}

func TestSalesWorksWithAnyStock(t *testing.T) {
	products, stock := sales.NewProducts(), &fakeStock{}
	products.Save(sales.Product{SKU: "pen", Name: "Pen", PriceCents: 150})
	want := sales.Order{OrderID: "o-1", SKU: "pen", Quantity: 4, TotalCents: 600}
	if got, err := sales.NewService(products, stock).PlaceOrder("o-1", "pen", 4); err != nil || got != want {
		t.Errorf("PlaceOrder = %v, %v; want %v", got, err, want)
	}
	if !slices.Equal(stock.asked, []string{"pen x4"}) {
		t.Errorf("the stock was asked %v", stock.asked)
	}
}

func TestReserveRefusesWithoutChangingAnything(t *testing.T) {
	items := warehouse.NewStockItems()
	items.Save(warehouse.StockItem{SKU: "pen", WeightGrams: 10, Bin: "C-2", OnHand: 3})
	service := warehouse.NewService(items)
	if service.Reserve("pen", 4) || service.Reserve("nope", 1) {
		t.Error("Reserve should refuse more than is on hand, and unknown skus")
	}
	if got, _ := service.Stock("pen"); got != 3 {
		t.Errorf("a refused Reserve left %d, want 3", got)
	}
	if !service.Reserve("pen", 3) {
		t.Error("Reserve(pen, 3) should succeed")
	}
	want := warehouse.StockItem{SKU: "pen", WeightGrams: 10, Bin: "C-2", OnHand: 0}
	if got, _ := items.Find("pen"); got != want {
		t.Errorf("the item is %v, want %v", got, want)
	}
}
