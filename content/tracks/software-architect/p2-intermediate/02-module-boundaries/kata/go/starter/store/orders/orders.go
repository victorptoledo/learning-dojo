// Package orders is what the orders module publishes.
package orders

type Confirmation struct {
	OrderID       string
	GoodsCents    int64
	Carrier       string
	ShippingCents int64
}

type Orders interface {
	// Place places an order for these quantities by sku, and ships it.
	Place(orderID string, quantities map[string]int) (Confirmation, error)
}
