package checkout

// LegacyCheckout is the checkout of the monolith. It still serves the users outside the rollout. In
// the real monolith, stock and payments were local tables in this same transaction; here it simply
// confirms the order.
type LegacyCheckout struct {
	orders *Orders
}

func NewLegacyCheckout(orders *Orders) *LegacyCheckout { return &LegacyCheckout{orders} }

func (l *LegacyCheckout) Checkout(request CheckoutRequest) CheckoutResult {
	// TODO: this writer knows only the old column.
	id := l.orders.Add(request, request.CustomerName, nil, Confirmed)
	return CheckoutResult{OrderID: id, Status: Confirmed, Path: "legacy"}
}
