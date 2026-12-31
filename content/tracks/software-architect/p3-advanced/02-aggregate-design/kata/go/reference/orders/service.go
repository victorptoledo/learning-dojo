package orders

import (
	"fmt"
)

// Service is the application service: load, ask the aggregate, save, publish. It has no rules
// of its own.
type Service struct {
	orders  *Repository
	publish func(DomainEvent)
}

func NewService(orders *Repository, publish func(DomainEvent)) *Service {
	return &Service{orders: orders, publish: publish}
}

func (s *Service) Create(id OrderID, customerID CustomerID, currency string) error {
	order, err := NewOrder(id, customerID, currency)
	if err != nil {
		return err
	}
	s.orders.Save(order)
	return nil
}

func (s *Service) AddLine(id OrderID, sku string, quantity int, unitPrice Money) error {
	return s.change(id, func(order *Order) error { return order.AddLine(sku, quantity, unitPrice) })
}

func (s *Service) Submit(id OrderID) error {
	return s.change(id, (*Order).Submit)
}

func (s *Service) Cancel(id OrderID, reason string) error {
	return s.change(id, func(order *Order) error { return order.Cancel(reason) })
}

func (s *Service) change(id OrderID, command func(*Order) error) error {
	order, ok := s.orders.Find(id)
	if !ok {
		return fmt.Errorf("unknown order %s", id)
	}
	if err := command(order); err != nil {
		return err
	}
	s.orders.Save(order)
	for _, event := range order.PullEvents() {
		s.publish(event)
	}
	return nil
}
