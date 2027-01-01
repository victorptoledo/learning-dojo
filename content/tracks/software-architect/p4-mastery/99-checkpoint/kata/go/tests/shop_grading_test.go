package dojo_test

import (
	"slices"
	"testing"

	"dojo/shop"
	"dojo/shop/checkout"
	"dojo/shop/pricing"
	"dojo/shop/pricing/strangler"
)

var cart = []checkout.Line{
	{SKU: "dune", Category: pricing.Books, UnitPriceCents: 1299, Quantity: 10},
	{SKU: "cable", Category: pricing.Electronics, UnitPriceCents: 899, Quantity: 3},
	{SKU: "tea", Category: pricing.Grocery, UnitPriceCents: 450, Quantity: 2},
}

// wantCart checks that the cart costs what the engine says.
func wantCart(t *testing.T, till *checkout.Checkout, member bool) {
	t.Helper()
	var want int64
	for _, line := range cart {
		want += enginePrice(t, pricing.Request{
			Category: line.Category, UnitPriceCents: line.UnitPriceCents, Quantity: line.Quantity, Member: member,
		})
	}
	if got, err := till.TotalCents(cart, member); err != nil || got != want {
		t.Errorf("TotalCents(member %v) = %d, %v; want %d", member, got, err, want)
	}
}

func TestCheckoutAsksThePortOncePerLineWithTheCustomerType(t *testing.T) {
	var asked []pricing.Request
	till := checkout.New(pricerFunc(func(request pricing.Request) (int64, error) {
		asked = append(asked, request)
		return 10, nil
	}))
	if got, err := till.TotalCents(cart, true); err != nil || got != 30 {
		t.Errorf("TotalCents = %d, %v; want 30", got, err)
	}
	want := []pricing.Request{
		{Category: pricing.Books, UnitPriceCents: 1299, Quantity: 10, Member: true},
		{Category: pricing.Electronics, UnitPriceCents: 899, Quantity: 3, Member: true},
		{Category: pricing.Grocery, UnitPriceCents: 450, Quantity: 2, Member: true},
	}
	if !slices.Equal(asked, want) {
		t.Errorf("asked %+v, want %+v", asked, want)
	}
	if got, err := till.TotalCents(nil, false); err != nil || got != 0 {
		t.Errorf("an empty cart costs %d, %v; want 0", got, err)
	}
}

func TestCheckoutReportsALineThatCannotBePriced(t *testing.T) {
	if got, err := shop.New().Checkout.TotalCents([]checkout.Line{{SKU: "dune", Category: pricing.Books}}, false); err == nil {
		t.Errorf("a line with quantity 0 costs %d, want an error", got)
	}
}

func TestTheShopPricesExactlyAsBeforeOnLegacy(t *testing.T) {
	app := shop.New()
	for category := range categoryCodes {
		if got := app.Pricing.Mode(category); got != strangler.Legacy {
			t.Errorf("%s starts on %s, want legacy", category, got)
		}
	}
	wantCart(t, app.Checkout, false)
	wantCart(t, app.Checkout, true)
}

func TestTheShopMigratesEveryCategoryThroughACleanShadowRun(t *testing.T) {
	app := shop.New()
	for category := range categoryCodes {
		wantRoute(t, app.Pricing, category, strangler.Shadow)
	}
	for _, member := range []bool{true, false, true} {
		wantCart(t, app.Checkout, member)
	}
	if log := app.Pricing.Mismatches(); len(log) > 0 {
		t.Errorf("the modern pricing disagrees with the engine: %+v", log)
	}
	for category := range categoryCodes {
		wantRoute(t, app.Pricing, category, strangler.Modern)
	}
	wantCart(t, app.Checkout, true)
}
