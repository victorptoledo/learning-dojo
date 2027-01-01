package pricing_test

import (
	"errors"
	"fmt"
	"os"

	"dojo/pricing"
)

const gradingVariable = "PRICING_BUG"

// When the variable names a bug, this run of the tests gets the mutant.
func init() {
	if bug := os.Getenv(gradingVariable); bug != "" {
		pricing.Total = gradingMutant(bug).total
	}
}

// gradingMutant is the pricing rules with one bug.
type gradingMutant string

func (bug gradingMutant) total(lines []pricing.Line, coupon string, tier pricing.Tier) (int64, error) {
	// pick returns the value with the bug when this mutant has it.
	pick := func(name string, wrong, right int64) int64 {
		if string(bug) == name {
			return wrong
		}
		return right
	}
	if len(lines) == 0 {
		if bug == "empty-cart" {
			return 499, nil
		}
		return 0, errors.New("empty cart")
	}
	var subtotal int64
	for _, line := range lines {
		quantity := int64(line.Quantity)
		if quantity < pick("quantity-zero", 0, 1) || quantity > pick("quantity-101", 101, 100) {
			return 0, fmt.Errorf("quantity must be between 1 and 100: %s", line.SKU)
		}
		lineTotal := line.UnitCents * quantity
		if quantity >= pick("bulk-boundary", 11, 10) {
			lineTotal = pick("unit-rounding", line.UnitCents*90/100*quantity, lineTotal*90/100)
		}
		subtotal += lineTotal
	}
	if bug == "gold-before-coupon" && tier == pricing.Gold {
		subtotal = subtotal * 95 / 100
	}
	if coupon != "" {
		if coupon != "SAVE5" && bug != "unknown-coupon" {
			return 0, fmt.Errorf("unknown coupon: %s", coupon)
		}
		if coupon == "SAVE5" && subtotal >= pick("coupon-boundary", 5_001, 5_000) {
			subtotal -= 500
		}
	}
	if bug != "gold-before-coupon" && tier == pricing.Gold {
		subtotal = (subtotal*95 + pick("gold-rounding", 50, 0)) / 100
	}
	if subtotal < pick("shipping-boundary", 3_001, 3_000) {
		subtotal += 499
	}
	return subtotal, nil
}
