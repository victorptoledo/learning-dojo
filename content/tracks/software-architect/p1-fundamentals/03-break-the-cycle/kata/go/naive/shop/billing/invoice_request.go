package billing

import (
	"dojo/shop/orders"
)

// InvoiceRequest is what billing needs to write an invoice.
type InvoiceRequest struct {
	OrderID, Customer string
	NetCents          int64
}

// RequestFor builds the request for an order.
func RequestFor(order *orders.Order) InvoiceRequest {
	request := InvoiceRequest{OrderID: order.ID, Customer: order.Customer}
	for _, line := range order.Lines {
		request.NetCents += int64(line.Quantity) * line.UnitPriceCents
	}
	return request
}
