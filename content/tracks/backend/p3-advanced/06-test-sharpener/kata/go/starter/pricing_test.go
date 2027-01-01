package pricing_test

import (
	"testing"

	"dojo/pricing"
)

// Your tests. Call pricing.Total in every test.

func TestASmallOrderPaysShipping(t *testing.T) {
	got, err := pricing.Total([]pricing.Line{{SKU: "mug", UnitCents: 1_000, Quantity: 1}}, "", pricing.Standard)
	if err != nil || got != 1_499 {
		t.Errorf("Total = %d, %v, want 1499", got, err)
	}
}
