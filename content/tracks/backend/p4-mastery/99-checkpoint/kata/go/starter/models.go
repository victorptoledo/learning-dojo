package checkout

type OrderStatus string

const (
	Pending   OrderStatus = "PENDING"
	Confirmed OrderStatus = "CONFIRMED"
	Cancelled OrderStatus = "CANCELLED"
)

// CheckoutRequest is the body of POST /checkout.
type CheckoutRequest struct {
	CustomerName string `json:"customerName"`
	SKU          string `json:"sku"`
	Quantity     int    `json:"quantity"`
	TotalCents   int64  `json:"totalCents"`
	Address      string `json:"address"`
}

// CheckoutResult is the answer to a checkout.
type CheckoutResult struct {
	OrderID int64       `json:"orderId"`
	Status  OrderStatus `json:"status"`
	Reason  string      `json:"reason,omitempty"`
	// Path is "saga" or "legacy": which implementation served the checkout.
	Path string `json:"path"`
}

// OrderView is what GET /orders/{id} shows.
type OrderView struct {
	ID       int64       `json:"id"`
	Customer string      `json:"customer"`
	Status   OrderStatus `json:"status"`
	Reason   string      `json:"reason,omitempty"`
}
