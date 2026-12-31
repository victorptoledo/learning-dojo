package dojo_test

import (
	"testing"

	"dojo/legacy/priceengine"
	"dojo/shop/pricing"
	"dojo/shop/pricing/legacy"
	"dojo/shop/pricing/modern"
)

var categoryCodes = map[pricing.Category]string{pricing.Books: "BK", pricing.Electronics: "EL", pricing.Grocery: "GR"}

func enginePrice(t *testing.T, request pricing.Request) int64 {
	t.Helper()
	customer := "G"
	if request.Member {
		customer = "M"
	}
	cents, err := priceengine.Calc(categoryCodes[request.Category], request.UnitPriceCents, request.Quantity, customer)
	if err != nil {
		t.Fatal(err)
	}
	return cents
}

func TestBothPricingsAgreeWithTheEngineToTheCent(t *testing.T) {
	for name, pricer := range map[string]pricing.Pricer{"legacy": legacy.Pricing{}, "modern": modern.Pricing{}} {
		t.Run(name, func(t *testing.T) {
			for category := range categoryCodes {
				for _, unit := range []int64{0, 1, 7, 99, 333, 999, 1000, 1001, 4999, 12345} {
					for _, quantity := range []int{1, 2, 3, 4, 9, 10, 11, 25} {
						for _, member := range []bool{false, true} {
							request := pricing.Request{Category: category, UnitPriceCents: unit, Quantity: quantity, Member: member}
							wantPrice(t, pricer, request, enginePrice(t, request))
						}
					}
				}
			}
		})
	}
}

func TestSomeKnownPrices(t *testing.T) {
	for _, c := range []struct {
		why     string
		request pricing.Request
		want    int64
	}{
		{"10 books: 10% off", pricing.Request{Category: pricing.Books, UnitPriceCents: 1000, Quantity: 10}, 9000},
		{"5% off, then 10% off, rounding down each time", pricing.Request{Category: pricing.Books, UnitPriceCents: 950, Quantity: 10, Member: true}, 8122},
		{"3% off, then the eco fee per item", pricing.Request{Category: pricing.Electronics, UnitPriceCents: 333, Quantity: 3}, 969 + 450},
		{"the handling fee before the discount", pricing.Request{Category: pricing.Grocery, UnitPriceCents: 999, Quantity: 1, Member: true}, 1169},
		{"no fee from 1000 cents", pricing.Request{Category: pricing.Grocery, UnitPriceCents: 1000, Quantity: 1}, 1000},
	} {
		t.Run(c.why, func(t *testing.T) { wantPrice(t, modern.Pricing{}, c.request, c.want) })
	}
}

func TestTheModernPricingRefusesBadLinesLikeTheEngine(t *testing.T) {
	for _, request := range []pricing.Request{
		{Category: pricing.Books, UnitPriceCents: 100, Quantity: 0},
		{Category: pricing.Grocery, UnitPriceCents: -1, Quantity: 1},
	} {
		if got, err := (modern.Pricing{}).PriceCents(request); err == nil {
			t.Errorf("PriceCents(%+v) = %d, want an error", request, got)
		}
	}
}
