package checkout

import (
	"context"
	"errors"
)

// CheckoutSaga is the new checkout: an orchestrated saga over the inventory, payment and shipping
// services.
type CheckoutSaga struct {
	orders    *Orders
	sagas     *SagaStore
	inventory InventoryService
	payments  PaymentService
	shipping  ShippingService
}

func NewCheckoutSaga(
	orders *Orders, sagas *SagaStore, inventory InventoryService, payments PaymentService, shipping ShippingService,
) *CheckoutSaga {
	return &CheckoutSaga{orders, sagas, inventory, payments, shipping}
}

// Start adds an order and its saga, and runs it.
func (c *CheckoutSaga) Start(ctx context.Context, request CheckoutRequest) (CheckoutResult, error) {
	saga := NewSaga(c.orders.Add(request, request.CustomerName, &request.CustomerName, Pending), request)
	c.sagas.Save(saga)
	return c.run(ctx, saga)
}

// Resume runs a saga on from the step it was saved at. A finished one only reports its result.
func (c *CheckoutSaga) Resume(ctx context.Context, sagaID string) (CheckoutResult, error) {
	saga, err := c.sagas.Get(sagaID)
	if err != nil {
		return CheckoutResult{}, err
	}
	return c.run(ctx, saga)
}

// ResumeStuck resumes every saga that is not finished, and returns how many; a scheduler would call
// this every minute.
func (c *CheckoutSaga) ResumeStuck(ctx context.Context) (int, error) {
	resumed := 0
	for _, saga := range c.sagas.All() {
		if saga.Finished() {
			continue
		}
		if _, err := c.run(ctx, saga); err != nil {
			return resumed, err
		}
		resumed++
	}
	return resumed, nil
}

func (c *CheckoutSaga) run(ctx context.Context, saga Saga) (CheckoutResult, error) {
	// Each save stands on its own, so a crash leaves the last saved step.
	for !saga.Finished() {
		next, err := c.runStep(ctx, saga)
		if refusal, ok := errors.AsType[*StepFailedError](err); ok {
			saga = saga.Fail(refusal.Reason)
		} else if err != nil {
			return CheckoutResult{}, err
		} else {
			saga = saga.MoveTo(next)
		}
		c.sagas.Save(saga)
	}
	order, _ := c.orders.Find(saga.OrderID)
	return CheckoutResult{order.ID, order.Status, order.Reason, "saga"}, nil
}

// runStep runs the current step and returns the next one.
func (c *CheckoutSaga) runStep(ctx context.Context, saga Saga) (SagaStep, error) {
	switch saga.Step {
	case Reserving:
		return Charging, c.inventory.Reserve(ctx, saga.ID, saga.Request.SKU, saga.Request.Quantity)
	// ... one case for each of the other steps
	case Charging:
		return Shipping, c.payments.Charge(ctx, saga.ID, saga.Request.TotalCents)
	case Shipping:
		if err := c.shipping.Schedule(ctx, saga.ID, saga.Request.Address); err != nil {
			return "", err
		}
		c.orders.SetStatus(saga.OrderID, Confirmed, "")
		return Done, nil
	default:
		return Compensated, c.compensate(ctx, saga)
	}
}

// compensate undoes, newest first, the steps before the one that failed. It is safe to run again.
func (c *CheckoutSaga) compensate(ctx context.Context, saga Saga) error {
	if saga.FailedAt == Shipping {
		if err := c.payments.Refund(ctx, saga.ID); err != nil {
			return err
		}
	}
	if saga.FailedAt == Shipping || saga.FailedAt == Charging {
		if err := c.inventory.Release(ctx, saga.ID); err != nil {
			return err
		}
	}
	c.orders.SetStatus(saga.OrderID, Cancelled, saga.Reason)
	return nil
}
