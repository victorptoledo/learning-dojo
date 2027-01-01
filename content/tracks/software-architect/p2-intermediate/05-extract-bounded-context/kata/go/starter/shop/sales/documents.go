// Package sales quotes prices and takes orders.
package sales

// Quote is what a customer is told. Do not change it.
type Quote struct {
	SKU        string
	Quantity   int
	TotalCents int64
}

// Order is a placed order. Do not change it.
type Order struct {
	OrderID, SKU string
	Quantity     int
	TotalCents   int64
}
