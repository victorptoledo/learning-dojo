package placing

import (
	"fmt"

	"dojo/shop/billing"
	"dojo/shop/orders"
)

// Service places orders and has them invoiced.
type Service struct {
	orders   *orders.Repository
	invoices *billing.InvoiceService
}

func NewService(repository *orders.Repository, invoices *billing.InvoiceService) *Service {
	return &Service{orders: repository, invoices: invoices}
}

func (s *Service) Place(id, customer string, lines ...orders.Line) (*orders.Order, error) {
	if _, ok := s.orders.Find(id); ok {
		return nil, fmt.Errorf("duplicate order %s", id)
	}
	order, err := orders.NewOrder(id, customer, lines...)
	if err != nil {
		return nil, err
	}
	s.orders.Save(order)
	return order, order.MarkInvoiced(s.invoices.InvoiceFor(order).ID)
}
