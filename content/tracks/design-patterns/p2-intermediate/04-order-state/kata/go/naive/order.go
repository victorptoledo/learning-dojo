package orders

import (
	"fmt"
	"slices"
	"strings"
)

// Order is naive: the states are values and the transitions are delegated, but Describe
// switches on the state's name. The structure tests must catch it.
type Order struct {
	id      string
	state   OrderState
	history []OrderState
}

// NewOrder is a created order.
func NewOrder(id string, totalCents int64) *Order {
	first := Created{TotalCents: totalCents}
	return &Order{id: id, state: first, history: []OrderState{first}}
}

func (o *Order) moveTo(next OrderState, err error) error {
	if err != nil {
		return err
	}
	o.state = next
	o.history = append(o.history, next)
	return nil
}

// Pay pays the order.
func (o *Order) Pay() error { return o.moveTo(o.state.Pay()) }

// Ship ships the order.
func (o *Order) Ship(tracking string) error { return o.moveTo(o.state.Ship(tracking)) }

// Deliver delivers the order.
func (o *Order) Deliver() error { return o.moveTo(o.state.Deliver()) }

// Cancel cancels the order.
func (o *Order) Cancel(reason string) error { return o.moveTo(o.state.Cancel(reason)) }

// State is the current state.
func (o *Order) State() OrderState { return o.state }

// History is every state the order has been in, oldest first, as a copy.
func (o *Order) History() []OrderState { return slices.Clone(o.history) }

// Status is the state's name in upper case.
func (o *Order) Status() string { return strings.ToUpper(o.state.Name()) }

// Describe is one line about the order.
func (o *Order) Describe() string {
	var text string
	switch o.state.Name() {
	case "created":
		text = "created"
	case "paid":
		text = "paid " + money(o.state.(Paid).TotalCents)
	case "shipped":
		text = "shipped with " + o.state.(Shipped).Tracking
	case "delivered":
		text = "delivered with " + o.state.(Delivered).Tracking
	default:
		c := o.state.(Cancelled)
		text = "cancelled (" + c.Reason + "), refunded " + money(c.RefundedCents)
	}
	return o.id + ": " + text
}

func money(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}
