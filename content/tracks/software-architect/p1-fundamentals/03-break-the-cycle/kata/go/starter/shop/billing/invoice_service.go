package billing

import (
	"fmt"
	"slices"

	"dojo/shop/orders"
)

// InvoiceService writes and keeps invoices.
type InvoiceService struct {
	invoices []Invoice
}

func (s *InvoiceService) InvoiceFor(order *orders.Order) Invoice {
	var net int64
	for _, line := range order.Lines {
		net += int64(line.Quantity) * line.UnitPriceCents
	}
	invoice := Invoice{
		ID:       fmt.Sprintf("INV-%d", len(s.invoices)+1),
		OrderID:  order.ID,
		Customer: order.Customer,
		NetCents: net,
		VATCents: (net*20 + 50) / 100,
	}
	s.invoices = append(s.invoices, invoice)
	return invoice
}

func (s *InvoiceService) Find(id string) (Invoice, bool) {
	at := slices.IndexFunc(s.invoices, func(invoice Invoice) bool { return invoice.ID == id })
	if at < 0 {
		return Invoice{}, false
	}
	return s.invoices[at], true
}

func (s *InvoiceService) All() []Invoice {
	return slices.Clone(s.invoices)
}
