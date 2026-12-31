// Package checkout totals carts.
package checkout

import (
	"fmt"

	"dojo/legacy/priceengine"
)

// Line is one line of a cart. CategoryCode is a code of the pricing engine.
type Line struct {
	SKU, CategoryCode string
	UnitPriceCents    int64
	Quantity          int
}

// TotalCents totals a cart, straight from the legacy engine.
func TotalCents(lines []Line, member bool) (int64, error) {
	customer := "G"
	if member {
		customer = "M"
	}
	var total int64
	for _, line := range lines {
		cents, err := priceengine.Calc(line.CategoryCode, line.UnitPriceCents, line.Quantity, customer)
		if err != nil {
			return 0, fmt.Errorf("%s: %w", line.SKU, err)
		}
		total += cents
	}
	return total, nil
}
