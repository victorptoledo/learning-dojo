package dojo_test

import (
	"testing"

	"dojo/shop/pricing"
	"dojo/shop/pricing/legacy"
	"dojo/shop/pricing/modern"
	"dojo/shop/pricing/strangler"
)

// pricerFunc is a function that provides pricing.Pricer.
type pricerFunc func(pricing.Request) (int64, error)

func (f pricerFunc) PriceCents(request pricing.Request) (int64, error) {
	return f(request)
}

func wantPrice(t *testing.T, pricer pricing.Pricer, request pricing.Request, want int64) {
	t.Helper()
	if got, err := pricer.PriceCents(request); err != nil || got != want {
		t.Errorf("PriceCents(%+v) = %d, %v; want %d", request, got, err, want)
	}
}

func TestModernAgreesWithLegacyOnAFewLines(t *testing.T) {
	for _, category := range []pricing.Category{pricing.Books, pricing.Electronics, pricing.Grocery} {
		for _, quantity := range []int{1, 3, 10} {
			request := pricing.Request{Category: category, UnitPriceCents: 333, Quantity: quantity, Member: true}
			want, err := legacy.Pricing{}.PriceCents(request)
			if err != nil {
				t.Fatal(err)
			}
			wantPrice(t, modern.Pricing{}, request, want)
		}
	}
}

func TestAShadowRunAnswersWithLegacyAndLogsDifferences(t *testing.T) {
	oneCent := pricerFunc(func(pricing.Request) (int64, error) { return 1, nil })
	routed := strangler.New(legacy.Pricing{}, oneCent)
	if err := routed.Route(pricing.Books, strangler.Shadow); err != nil {
		t.Fatal(err)
	}
	wantPrice(t, routed, pricing.Request{Category: pricing.Books, UnitPriceCents: 1000, Quantity: 1}, 1000)
	if log := routed.Mismatches(); len(log) != 1 || log[0].LegacyCents != 1000 {
		t.Errorf("Mismatches() = %+v, want one with the legacy price 1000", log)
	}
}
