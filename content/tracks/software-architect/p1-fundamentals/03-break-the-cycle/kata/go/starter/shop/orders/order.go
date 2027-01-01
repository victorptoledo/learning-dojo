package orders

import (
	"errors"
	"fmt"
	"slices"
)

// Status is where an order is in its life.
type Status string

const (
	Placed   Status = "PLACED"
	Invoiced Status = "INVOICED"
	Paid     Status = "PAID"
)

// Line is one product in an order.
type Line struct {
	SKU            string
	Quantity       int
	UnitPriceCents int64
}

// Order is an order and where it is in its life.
type Order struct {
	ID, Customer string
	Lines        []Line
	Status       Status
	InvoiceID    string
}

func NewOrder(id, customer string, lines ...Line) (*Order, error) {
	if len(lines) == 0 {
		return nil, errors.New("an order needs at least one line")
	}
	for _, line := range lines {
		if line.Quantity <= 0 || line.UnitPriceCents < 0 {
			return nil, fmt.Errorf("bad line for %s", line.SKU)
		}
	}
	return &Order{ID: id, Customer: customer, Lines: slices.Clone(lines), Status: Placed}, nil
}

func (o *Order) MarkInvoiced(invoiceID string) error {
	if o.Status != Placed {
		return fmt.Errorf("order %s is %s", o.ID, o.Status)
	}
	o.InvoiceID, o.Status = invoiceID, Invoiced
	return nil
}

func (o *Order) MarkPaid() error {
	if o.Status != Invoiced {
		return fmt.Errorf("order %s is %s", o.ID, o.Status)
	}
	o.Status = Paid
	return nil
}
