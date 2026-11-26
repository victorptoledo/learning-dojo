// Package orders follows an order through its life cycle.
package orders

import "errors"

// TransitionError says that an order cannot take a step from the state it is in.
type TransitionError struct {
	Action string // "pay", "ship", "deliver", "cancel"
	State  string // "created", "paid", ...
}

func (e *TransitionError) Error() string {
	return "cannot " + e.Action + " an order that is " + e.State
}

// ErrNoTracking means a shipment was given an empty tracking number.
var ErrNoTracking = errors.New("a shipment needs a tracking number")
