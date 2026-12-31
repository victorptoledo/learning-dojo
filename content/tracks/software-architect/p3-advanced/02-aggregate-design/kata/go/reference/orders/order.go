package orders

import (
	"errors"
	"fmt"
	"slices"
	"strings"
)

type OrderStatus string

const (
	Draft     OrderStatus = "draft"
	Submitted OrderStatus = "submitted"
	Cancelled OrderStatus = "cancelled"
)

const (
	maxLines   = 10
	limitCents = 1_000_000
)

// OrderLine is a line inside the order aggregate; only the root creates and replaces them.
type OrderLine struct {
	SKU       string
	Quantity  int
	UnitPrice Money
}

// Order is the aggregate root: every change goes through a method that keeps the invariants.
type Order struct {
	id         OrderID
	customerID CustomerID
	currency   string
	status     OrderStatus
	lines      []OrderLine
	events     []DomainEvent
}

// NewOrder starts a draft.
func NewOrder(id OrderID, customerID CustomerID, currency string) (*Order, error) {
	if strings.TrimSpace(string(id)) == "" || strings.TrimSpace(string(customerID)) == "" {
		return nil, errors.New("an order needs an id and a customer id")
	}
	if _, err := NewMoney(0, currency); err != nil {
		return nil, err
	}
	return &Order{id: id, customerID: customerID, currency: currency, status: Draft}, nil
}

func (o *Order) ID() OrderID            { return o.id }
func (o *Order) CustomerID() CustomerID { return o.customerID }
func (o *Order) Currency() string       { return o.currency }
func (o *Order) Status() OrderStatus    { return o.status }

// Lines returns a copy of the lines.
func (o *Order) Lines() []OrderLine {
	return slices.Clone(o.lines)
}

func (o *Order) Total() Money {
	return Money{cents: totalCents(o.lines), currency: o.currency}
}

func (o *Order) AddLine(sku string, quantity int, unitPrice Money) error {
	if err := o.requireDraft(); err != nil {
		return err
	}
	if quantity < 1 || unitPrice.currency != o.currency {
		return fmt.Errorf("bad line for %s", sku)
	}
	if unitPrice.cents > 0 && int64(quantity) > limitCents/unitPrice.cents {
		return errors.New("order total above limit") // before the product can overflow
	}
	next := o.Lines()
	at := o.indexOf(sku)
	switch {
	case at >= 0 && next[at].UnitPrice != unitPrice:
		return fmt.Errorf("price changed for %s", sku)
	case at >= 0:
		next[at].Quantity += quantity
	case len(next) == maxLines:
		return errors.New("an order has at most 10 lines")
	default:
		next = append(next, OrderLine{SKU: sku, Quantity: quantity, UnitPrice: unitPrice})
	}
	if totalCents(next) > limitCents {
		return errors.New("order total above limit")
	}
	o.lines = next
	return nil
}

func (o *Order) RemoveLine(sku string) error {
	if err := o.requireDraft(); err != nil {
		return err
	}
	at := o.indexOf(sku)
	if at < 0 {
		return fmt.Errorf("no line for %s", sku)
	}
	o.lines = slices.Delete(o.lines, at, at+1)
	return nil
}

func (o *Order) Submit() error {
	if err := o.requireDraft(); err != nil {
		return err
	}
	if len(o.lines) == 0 {
		return errors.New("an empty order cannot be submitted")
	}
	o.status = Submitted
	o.events = append(o.events, OrderSubmitted{OrderID: o.id, CustomerID: o.customerID, Total: o.Total()})
	return nil
}

func (o *Order) Cancel(reason string) error {
	if o.status == Cancelled {
		return errors.New("order is cancelled")
	}
	o.status = Cancelled
	o.events = append(o.events, OrderCancelled{OrderID: o.id, Reason: reason})
	return nil
}

// PullEvents returns the events recorded since the last call, and forgets them.
func (o *Order) PullEvents() []DomainEvent {
	pulled := o.events
	o.events = nil
	return pulled
}

func (o *Order) requireDraft() error {
	if o.status != Draft {
		return fmt.Errorf("order is %s", o.status)
	}
	return nil
}

func (o *Order) indexOf(sku string) int {
	return slices.IndexFunc(o.lines, func(line OrderLine) bool { return line.SKU == sku })
}

func totalCents(lines []OrderLine) int64 {
	var total int64
	for _, line := range lines {
		total += line.UnitPrice.Times(line.Quantity).cents
	}
	return total
}
