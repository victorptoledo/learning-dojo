// Package modern holds the new pricing rules: the same results as the legacy engine, one small
// rule per category.
package modern

import (
	"errors"
	"fmt"

	"dojo/shop/pricing"
)

const (
	ecoFeeCents     = 150
	smallOrderCents = 1000
	handlingCents   = 300
)

// Pricing provides pricing.Pricer.
type Pricing struct{}

func (Pricing) PriceCents(request pricing.Request) (int64, error) {
	if request.Quantity < 1 || request.UnitPriceCents < 0 {
		return 0, errors.New("bad line")
	}
	base := request.UnitPriceCents * int64(request.Quantity)
	switch request.Category {
	case pricing.Books:
		return books(base, request.Quantity, request.Member), nil
	case pricing.Electronics:
		return electronics(base, request.Quantity), nil
	case pricing.Grocery:
		return grocery(base, request.Member), nil
	default:
		return 0, fmt.Errorf("unknown category %s", request.Category)
	}
}

func books(cents int64, quantity int, member bool) int64 {
	if member {
		cents = percentOf(cents, 95)
	}
	if quantity >= 10 {
		cents = percentOf(cents, 90)
	}
	return cents
}

func electronics(cents int64, quantity int) int64 {
	if quantity >= 3 {
		cents = percentOf(cents, 97)
	}
	return cents + ecoFeeCents*int64(quantity)
}

func grocery(cents int64, member bool) int64 {
	if cents < smallOrderCents {
		cents += handlingCents
	}
	if member {
		cents = percentOf(cents, 90)
	}
	return cents
}

// percentOf rounds down at every step, as the invoices always have.
func percentOf(cents, percent int64) int64 {
	return cents * percent / 100
}
