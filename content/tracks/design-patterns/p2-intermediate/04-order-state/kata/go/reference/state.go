package orders

import "strings"

// OrderState is the state of an order. Each state is a comparable struct that carries only
// the data that exists in that state; it allows its own transitions and refuses the others.
// The unexported marker method closes the family: only this package's five states have it.
type OrderState interface {
	Name() string
	Pay() (OrderState, error)
	Ship(tracking string) (OrderState, error)
	Deliver() (OrderState, error)
	Cancel(reason string) (OrderState, error)
	isOrderState()
}

func refused(action string, state OrderState) error {
	return &TransitionError{Action: action, State: state.Name()}
}

// Created is a new order.
type Created struct{ TotalCents int64 }

// Paid is a paid order.
type Paid struct{ TotalCents int64 }

// Shipped is an order on its way.
type Shipped struct{ Tracking string }

// Delivered is an order that arrived.
type Delivered struct{ Tracking string }

// Cancelled is an order that will not ship, with what was refunded.
type Cancelled struct {
	Reason        string
	RefundedCents int64
}

func (Created) isOrderState()   {}
func (Paid) isOrderState()      {}
func (Shipped) isOrderState()   {}
func (Delivered) isOrderState() {}
func (Cancelled) isOrderState() {}

// Name is "created".
func (Created) Name() string { return "created" }

// Pay moves to Paid.
func (s Created) Pay() (OrderState, error) { return Paid(s), nil }

// Ship is refused.
func (s Created) Ship(string) (OrderState, error) { return nil, refused("ship", s) }

// Deliver is refused.
func (s Created) Deliver() (OrderState, error) { return nil, refused("deliver", s) }

// Cancel refunds nothing.
func (Created) Cancel(reason string) (OrderState, error) { return Cancelled{Reason: reason}, nil }

// Name is "paid".
func (Paid) Name() string { return "paid" }

// Pay is refused.
func (s Paid) Pay() (OrderState, error) { return nil, refused("pay", s) }

// Ship needs a tracking number.
func (Paid) Ship(tracking string) (OrderState, error) {
	if strings.TrimSpace(tracking) == "" {
		return nil, ErrNoTracking
	}
	return Shipped{Tracking: tracking}, nil
}

// Deliver is refused.
func (s Paid) Deliver() (OrderState, error) { return nil, refused("deliver", s) }

// Cancel refunds the total.
func (s Paid) Cancel(reason string) (OrderState, error) {
	return Cancelled{Reason: reason, RefundedCents: s.TotalCents}, nil
}

// Name is "shipped".
func (Shipped) Name() string { return "shipped" }

// Pay is refused.
func (s Shipped) Pay() (OrderState, error) { return nil, refused("pay", s) }

// Ship is refused.
func (s Shipped) Ship(string) (OrderState, error) { return nil, refused("ship", s) }

// Deliver moves to Delivered.
func (s Shipped) Deliver() (OrderState, error) { return Delivered(s), nil }

// Cancel is refused.
func (s Shipped) Cancel(string) (OrderState, error) { return nil, refused("cancel", s) }

// Name is "delivered".
func (Delivered) Name() string { return "delivered" }

// Pay is refused.
func (s Delivered) Pay() (OrderState, error) { return nil, refused("pay", s) }

// Ship is refused.
func (s Delivered) Ship(string) (OrderState, error) { return nil, refused("ship", s) }

// Deliver is refused.
func (s Delivered) Deliver() (OrderState, error) { return nil, refused("deliver", s) }

// Cancel is refused.
func (s Delivered) Cancel(string) (OrderState, error) { return nil, refused("cancel", s) }

// Name is "cancelled".
func (Cancelled) Name() string { return "cancelled" }

// Pay is refused.
func (s Cancelled) Pay() (OrderState, error) { return nil, refused("pay", s) }

// Ship is refused.
func (s Cancelled) Ship(string) (OrderState, error) { return nil, refused("ship", s) }

// Deliver is refused.
func (s Cancelled) Deliver() (OrderState, error) { return nil, refused("deliver", s) }

// Cancel is refused.
func (s Cancelled) Cancel(string) (OrderState, error) { return nil, refused("cancel", s) }
