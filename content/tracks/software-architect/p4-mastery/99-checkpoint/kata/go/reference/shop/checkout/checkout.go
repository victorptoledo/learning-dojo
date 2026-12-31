// Package checkout totals carts.
package checkout

import (
	"fmt"

	"dojo/shop/pricing"
)

// Line is one line of a cart.
type Line struct {
	SKU            string
	Category       pricing.Category
	UnitPriceCents int64
	Quantity       int
}

// Checkout totals a cart through the pricing port: it cannot tell which engine answers.
type Checkout struct {
	pricer pricing.Pricer
}

func New(pricer pricing.Pricer) *Checkout {
	return &Checkout{pricer: pricer}
}

func (c *Checkout) TotalCents(lines []Line, member bool) (int64, error) {
	var total int64
	for _, line := range lines {
		cents, err := c.pricer.PriceCents(pricing.Request{
			Category: line.Category, UnitPriceCents: line.UnitPriceCents, Quantity: line.Quantity, Member: member,
		})
		if err != nil {
			return 0, fmt.Errorf("%s: %w", line.SKU, err)
		}
		total += cents
	}
	return total, nil
}
