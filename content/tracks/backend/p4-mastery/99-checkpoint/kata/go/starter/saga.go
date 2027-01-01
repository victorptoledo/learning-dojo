package checkout

import (
	"context"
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
	panic("todo add the order and its saga, and run it")
}

// Resume runs a saga on from the step it was saved at. A finished one only reports its result.
func (c *CheckoutSaga) Resume(ctx context.Context, sagaID string) (CheckoutResult, error) {
	panic("todo run the saga on")
}

// ResumeStuck resumes every saga that is not finished, and returns how many; a scheduler would call
// this every minute.
func (c *CheckoutSaga) ResumeStuck(ctx context.Context) (int, error) {
	panic("todo resume the sagas that are not finished")
}
