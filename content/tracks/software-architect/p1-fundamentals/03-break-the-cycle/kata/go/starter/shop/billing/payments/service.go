package payments

import (
	"errors"
	"fmt"

	"dojo/shop/billing"
	"dojo/shop/orders"
)

// ErrAlreadyPaid is returned when an invoice is paid a second time.
var ErrAlreadyPaid = errors.New("invoice already paid")

// Service records payments of invoices.
type Service struct {
	invoices *billing.InvoiceService
	orders   *orders.Repository
	paid     map[string]bool
}

func NewService(invoices *billing.InvoiceService, repository *orders.Repository) *Service {
	return &Service{invoices: invoices, orders: repository, paid: map[string]bool{}}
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
	order, ok := s.orders.Find(invoice.OrderID)
	if !ok {
		return fmt.Errorf("unknown order %s", invoice.OrderID)
	}
	return order.MarkPaid()
}
