// Characterisation tests: they pin today's prices, so they pass before and after the
// refactoring. Keep them green while you move the code.
package shipping_test

import (
	"testing"

	"dojo/shipping"
)

func quote(t *testing.T, method string, parcel shipping.Parcel) int64 {
	t.Helper()
	price, err := shipping.DefaultCalculator().QuoteCents(method, parcel)
	if err != nil {
		t.Fatalf("QuoteCents(%q, %+v) failed: %v", method, parcel, err)
	}
	return price
}

func TestStandardAddsPerStartedKiloAboveTwoAndAbroad(t *testing.T) {
	if got := quote(t, "standard", shipping.Parcel{Grams: 1500, Country: "PT"}); got != 499 {
		t.Errorf("got %d, want 499", got)
	}
	if got := quote(t, "standard", shipping.Parcel{Grams: 3200, Country: "ES"}); got != 499+2*150+700 {
		t.Errorf("got %d, want %d", got, 499+2*150+700)
	}
}

func TestExpressDoublesAbroadAndFragileCostsExtra(t *testing.T) {
	if got := quote(t, "express", shipping.Parcel{Grams: 1200, Country: "PT", Fragile: true}); got != 1299+2*250+300 {
		t.Errorf("got %d", got)
	}
	if got := quote(t, "express", shipping.Parcel{Grams: 800, Country: "FR"}); got != (1299+250)*2 {
		t.Errorf("got %d", got)
	}
}

func TestPickupAndFreightHaveLimits(t *testing.T) {
	if got := quote(t, "pickup", shipping.Parcel{Grams: 9000, Country: "PT", Fragile: true}); got != 199 {
		t.Errorf("got %d", got)
	}
	if _, err := shipping.DefaultCalculator().QuoteCents("pickup", shipping.Parcel{Grams: 12_000, Country: "PT"}); err == nil {
		t.Errorf("pickup should refuse a 12 kg parcel")
	}
	if got := quote(t, "freight", shipping.Parcel{Grams: 30_500, Country: "DE"}); got != 4500+31*80 {
		t.Errorf("got %d", got)
	}
}

func TestUnknownMethodsAreRefused(t *testing.T) {
	_, err := shipping.DefaultCalculator().QuoteCents("teleport", shipping.Parcel{Grams: 100, Country: "PT"})
	if err == nil || err.Error() != "unknown shipping method: teleport" {
		t.Errorf("got error %v", err)
	}
}
