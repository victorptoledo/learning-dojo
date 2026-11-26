package orders

import (
	"fmt"
	"strings"
)

// Order is an order and its life cycle: created, paid, shipped, delivered, or cancelled. The
// status is a string, every method re-checks it, and the fields that only make sense in one
// status (the tracking number, the refund) sit next to each other whether they apply or not.
type Order struct {
	id             string
	totalCents     int64
	status         string
	trackingNumber string
	cancelReason   string
	refundedCents  int64
}

// NewOrder is a created order.
func NewOrder(id string, totalCents int64) *Order {
	return &Order{id: id, totalCents: totalCents, status: "CREATED"}
}

func (o *Order) refuse(action string) error {
	return &TransitionError{Action: action, State: strings.ToLower(o.status)}
}

// Pay pays a created order.
func (o *Order) Pay() error {
	if o.status != "CREATED" {
		return o.refuse("pay")
	}
	o.status = "PAID"
	return nil
}

// Ship ships a paid order.
func (o *Order) Ship(tracking string) error {
	if o.status != "PAID" {
		return o.refuse("ship")
	}
	if strings.TrimSpace(tracking) == "" {
		return ErrNoTracking
	}
	o.trackingNumber = tracking
	o.status = "SHIPPED"
	return nil
}

// Deliver delivers a shipped order.
func (o *Order) Deliver() error {
	if o.status != "SHIPPED" {
		return o.refuse("deliver")
	}
	o.status = "DELIVERED"
	return nil
}

// Cancel cancels a created or paid order, refunding what was paid.
func (o *Order) Cancel(reason string) error {
	if o.status == "CREATED" {
		o.refundedCents = 0
	} else if o.status == "PAID" {
		o.refundedCents = o.totalCents
	} else {
		return o.refuse("cancel")
	}
	o.cancelReason = reason
	o.status = "CANCELLED"
	return nil
}

// Status is the status in upper case.
func (o *Order) Status() string { return o.status }

// Describe is one line about the order.
func (o *Order) Describe() string {
	if o.status == "CREATED" {
		return o.id + ": created"
	} else if o.status == "PAID" {
		return o.id + ": paid " + money(o.totalCents)
	} else if o.status == "SHIPPED" {
		return o.id + ": shipped with " + o.trackingNumber
	} else if o.status == "DELIVERED" {
		return o.id + ": delivered with " + o.trackingNumber
	}
	return o.id + ": cancelled (" + o.cancelReason + "), refunded " + money(o.refundedCents)
}

func money(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}
