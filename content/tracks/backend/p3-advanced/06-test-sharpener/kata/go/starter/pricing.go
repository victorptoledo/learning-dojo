package pricing

import (
	"errors"
	"fmt"
)

type Tier int

const (
	Standard Tier = iota
	Gold
)

type Line struct {
	SKU       string
	UnitCents int64
	Quantity  int
}

// Total returns the amount to charge, in cents. See README.md for the rules. It is a variable so
// that the grading tests can run your tests against other implementations.
var Total func(lines []Line, coupon string, tier Tier) (int64, error) = standardTotal

// standardTotal is given and correct: the rules your tests must pin down. Do not change it.
func standardTotal(lines []Line, coupon string, tier Tier) (int64, error) {
	if len(lines) == 0 {
		return 0, errors.New("empty cart")
	}
	var subtotal int64
	for _, line := range lines {
		if line.Quantity < 1 || line.Quantity > 100 {
			return 0, fmt.Errorf("quantity must be between 1 and 100: %s", line.SKU)
		}
		lineTotal := line.UnitCents * int64(line.Quantity)
		if line.Quantity >= 10 {
			lineTotal = lineTotal * 90 / 100
		}
		subtotal += lineTotal
	}
	if coupon != "" {
		if coupon != "SAVE5" {
			return 0, fmt.Errorf("unknown coupon: %s", coupon)
		}
		if subtotal >= 5_000 {
			subtotal -= 500
		}
	}
	if tier == Gold {
		subtotal = subtotal * 95 / 100
	}
	if subtotal < 3_000 {
		subtotal += 499
	}
	return subtotal, nil
}
