package orders

import (
	"fmt"
)

// Service is where the rules live today: some of them, in some methods.
type Service struct {
	orders  *Repository
	publish func(string)
}

func NewService(orders *Repository, publish func(string)) *Service {
	return &Service{orders: orders, publish: publish}
}

func (s *Service) AddLine(orderID, sku string, quantity int, unitPriceCents int64) error {
	order, ok := s.orders.Find(orderID)
	if !ok {
		return fmt.Errorf("unknown order %s", orderID)
	}
	if order.Status != "draft" {
		return fmt.Errorf("order is %s", order.Status)
	}
	order.TotalCents += int64(quantity) * unitPriceCents
	for i := range order.Lines {
		if order.Lines[i].SKU == sku {
			order.Lines[i].Quantity += quantity
			return nil
		}
	}
	order.Lines = append(order.Lines, OrderLine{SKU: sku, Quantity: quantity, UnitPriceCents: unitPriceCents})
	return nil
}

func (s *Service) Submit(orderID string) error {
	order, ok := s.orders.Find(orderID)
	if !ok {
		return fmt.Errorf("unknown order %s", orderID)
	}
	order.Status = "submitted"
	s.publish(fmt.Sprintf("submitted %s for %s", orderID, order.Customer.Name))
	return nil
}
