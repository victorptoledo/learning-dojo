package payments

import (
	"errors"
	"fmt"

	"dojo/shop/billing"
)

// ErrAlreadyPaid is returned when an invoice is paid a second time.
var ErrAlreadyPaid = errors.New("invoice already paid")

// Listener is a port: billing announces a paid invoice without knowing who listens.
type Listener interface {
	InvoicePaid(orderID string) error
}

// Service records payments of invoices.
type Service struct {
	invoices *billing.InvoiceService
	listener Listener
	paid     map[string]bool
}

func NewService(invoices *billing.InvoiceService, listener Listener) *Service {
	return &Service{invoices: invoices, listener: listener, paid: map[string]bool{}}
}

func (s *Service) RecordPayment(invoiceID string, cents int64) error {
	invoice, ok := s.invoices.Find(invoiceID)
	if !ok {
		return fmt.Errorf("unknown invoice %s", invoiceID)
	}
	if cents != invoice.TotalCents() {
		return fmt.Errorf("amount does not match invoice %s", invoiceID)
	}
	if s.paid[invoiceID] {
		return fmt.Errorf("%w: %s", ErrAlreadyPaid, invoiceID)
	}
	s.paid[invoiceID] = true
	return s.listener.InvoicePaid(invoice.OrderID)
}
