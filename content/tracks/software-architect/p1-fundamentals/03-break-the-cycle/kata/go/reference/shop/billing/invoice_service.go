package billing

import (
	"fmt"
	"slices"
)

// InvoiceService writes and keeps invoices.
type InvoiceService struct {
	invoices []Invoice
}

func (s *InvoiceService) Invoice(request InvoiceRequest) Invoice {
	invoice := Invoice{
		ID:       fmt.Sprintf("INV-%d", len(s.invoices)+1),
		OrderID:  request.OrderID,
		Customer: request.Customer,
		NetCents: request.NetCents,
		VATCents: (request.NetCents*20 + 50) / 100,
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
