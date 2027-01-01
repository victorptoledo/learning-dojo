package checkout

import (
	"context"
	"errors"
)

// StepFailedError says that a service refused the step for a business reason (out of stock, card
// declined).
type StepFailedError struct {
	Reason string
}

func (e *StepFailedError) Error() string { return e.Reason }

// ErrCrash stands for the process dying in the middle of a saga (a deploy, an out-of-memory kill). It
// is not a business failure. What was saved before it is all that a later run has.
var ErrCrash = errors.New("the process died")

// InventoryService is a remote service. Every call to a service is idempotent by sagaID.
type InventoryService interface {
	// Reserve returns a *StepFailedError when it is out of stock.
	Reserve(ctx context.Context, sagaID, sku string, quantity int) error
	// Release gives back what this saga reserved; nothing if it reserved nothing.
	Release(ctx context.Context, sagaID string) error
}

type PaymentService interface {
	// Charge returns a *StepFailedError when the card is declined.
	Charge(ctx context.Context, sagaID string, cents int64) error
	// Refund gives back what this saga charged; nothing if it charged nothing.
	Refund(ctx context.Context, sagaID string) error
}

type ShippingService interface {
	// Schedule returns a *StepFailedError when nobody can deliver there.
	Schedule(ctx context.Context, sagaID, address string) error
}
