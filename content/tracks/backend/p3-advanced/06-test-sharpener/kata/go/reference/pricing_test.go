package pricing_test

import (
	"testing"

	"dojo/pricing"
)

func TestTotal(t *testing.T) {
	tests := []struct {
		name     string
		cents    int64
		quantity int
		coupon   string
		tier     pricing.Tier
		want     int64
	}{
		{"a small order pays shipping", 1_000, 1, "", pricing.Standard, 1_499},
		{"the coupon does nothing below 5000", 4_999, 1, "SAVE5", pricing.Standard, 4_999},
		{"the coupon works from 5000", 5_000, 1, "SAVE5", pricing.Standard, 4_500},
		{"just below 3000 pays shipping", 2_999, 1, "", pricing.Standard, 2_999 + 499},
		{"exactly 3000 does not", 3_000, 1, "", pricing.Standard, 3_000},
		{"nine units have no discount", 1_000, 9, "", pricing.Standard, 9_000},
		{"ten units get the bulk discount", 1_000, 10, "", pricing.Standard, 9_000},
		{"100 units are fine", 100, 100, "", pricing.Standard, 9_000},
		// 10 x 15 = 150, 10 % off = 135 (per unit it would be 13 x 10 = 130), plus shipping.
		{"the discount rounds the line and not each unit", 15, 10, "", pricing.Standard, 135 + 499},
		// 5 200 - 500 = 4 700, then 5 % off. Gold first would give 4 940 and no coupon.
		{"gold comes after the coupon", 5_200, 1, "SAVE5", pricing.Gold, 4_465},
		// 3 010 x 0.95 = 2 859.5, so 2 859: below 3 000, and shipping is added.
		{"gold rounds down", 3_010, 1, "", pricing.Gold, 2_859 + 499},
	}
	for _, test := range tests {
		t.Run(test.name, func(t *testing.T) {
			lines := []pricing.Line{{SKU: "lamp", UnitCents: test.cents, Quantity: test.quantity}}
			got, err := pricing.Total(lines, test.coupon, test.tier)
			if err != nil || got != test.want {
				t.Errorf("Total = %d, %v, want %d", got, err, test.want)
			}
		})
	}
}

func TestTotalRefuses(t *testing.T) {
	tests := []struct {
		name   string
		lines  []pricing.Line
		coupon string
	}{
		{"an empty cart", nil, ""},
		{"0 units", []pricing.Line{{SKU: "pen", UnitCents: 100, Quantity: 0}}, ""},
		{"101 units", []pricing.Line{{SKU: "pen", UnitCents: 100, Quantity: 101}}, ""},
		{"an unknown coupon", []pricing.Line{{SKU: "lamp", UnitCents: 5_000, Quantity: 1}}, "FREE"},
	}
	for _, test := range tests {
		t.Run(test.name, func(t *testing.T) {
			if got, err := pricing.Total(test.lines, test.coupon, pricing.Standard); err == nil {
				t.Errorf("Total = %d, want an error", got)
			}
		})
	}
}
