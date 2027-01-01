package domain

import (
	"errors"
	"fmt"
	"slices"

	"dojo/shop/infra"
)

// OrderLine is one product in an order.
type OrderLine struct {
	SKU            string
	Quantity       int
	UnitPriceCents int64
}

// Order is an order in the currency the customer pays in. NewOrder checks it.
type Order struct {
	ID       string
	Currency string
	Lines    []OrderLine
}

func NewOrder(id, currency string, lines ...OrderLine) (Order, error) {
	if len(lines) == 0 {
		return Order{}, errors.New("an order needs at least one line")
	}
	for _, line := range lines {
		if line.Quantity <= 0 || line.UnitPriceCents < 0 {
			return Order{}, fmt.Errorf("bad line for %s", line.SKU)
		}
	}
	return Order{ID: id, Currency: currency, Lines: slices.Clone(lines)}, nil
}

func (o Order) TotalCents() int64 {
	var total int64
	for _, line := range o.Lines {
		total += int64(line.Quantity) * line.UnitPriceCents
	}
	return total
}

// ToRow is the row the order table stores.
func (o Order) ToRow(totalEuroCents int64) infra.OrderRow {
	return infra.OrderRow{ID: o.ID, LineCount: len(o.Lines), TotalEuroCents: totalEuroCents}
}
