package checkout

// LegacyCheckout is the checkout of the monolith. It still serves the users outside the rollout. In
// the real monolith, stock and payments were local tables in this same transaction; here it simply
// confirms the order.
type LegacyCheckout struct {
	orders *Orders
}

func NewLegacyCheckout(orders *Orders) *LegacyCheckout { return &LegacyCheckout{orders} }

func (l *LegacyCheckout) Checkout(request CheckoutRequest) CheckoutResult {
	// Every writer fills both columns during the migration, or the backfill never finishes.
	id := l.orders.Add(request, request.CustomerName, &request.CustomerName, Confirmed)
	return CheckoutResult{OrderID: id, Status: Confirmed, Path: "legacy"}
}
