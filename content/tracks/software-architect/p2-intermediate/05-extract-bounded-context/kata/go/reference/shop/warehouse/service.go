// Package warehouse looks after the shelves.
package warehouse

import (
	"fmt"
)

type Service struct {
	items *StockItems
}

func NewService(items *StockItems) *Service {
	return &Service{items: items}
}

// Reserve takes quantity off the shelf, or returns false and changes nothing.
func (s *Service) Reserve(sku string, quantity int) bool {
	item, ok := s.items.Find(sku)
	if !ok || quantity < 1 || item.OnHand < quantity {
		return false
	}
	item.OnHand -= quantity
	s.items.Save(item)
	return true
}

func (s *Service) Receive(sku string, quantity int) error {
	if quantity < 1 {
		return fmt.Errorf("bad quantity %d", quantity)
	}
	item, err := s.item(sku)
	if err != nil {
		return err
	}
	item.OnHand += quantity
	s.items.Save(item)
	return nil
}

func (s *Service) PickLocation(sku string) (string, error) {
	item, err := s.item(sku)
	return item.Bin, err
}

func (s *Service) Stock(sku string) (int, error) {
	item, err := s.item(sku)
	return item.OnHand, err
}

func (s *Service) item(sku string) (StockItem, error) {
	item, ok := s.items.Find(sku)
	if !ok {
		return StockItem{}, fmt.Errorf("unknown sku %s", sku)
	}
	return item, nil
}
