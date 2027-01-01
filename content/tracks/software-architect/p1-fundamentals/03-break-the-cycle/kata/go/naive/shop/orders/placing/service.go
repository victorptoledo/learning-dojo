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
	request := billing.InvoiceRequest{OrderID: id, Customer: customer}
	for _, line := range lines {
		request.NetCents += int64(line.Quantity) * line.UnitPriceCents
	}
	return order, order.MarkInvoiced(s.invoices.Invoice(request).ID)
}
