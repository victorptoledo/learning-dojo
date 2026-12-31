// Package warehouse looks after the shelves.
package warehouse

import (
	"fmt"

	"dojo/shop/catalog"
)

type Service struct {
	products *catalog.Repository
}

func NewService(products *catalog.Repository) *Service {
	return &Service{products: products}
}

func (s *Service) Receive(sku string, quantity int) error {
	if quantity < 1 {
		return fmt.Errorf("bad quantity %d", quantity)
	}
	product, err := s.product(sku)
	if err != nil {
		return err
	}
	product.StockOnHand += quantity
	return nil
}

func (s *Service) PickLocation(sku string) (string, error) {
	product, err := s.product(sku)
	if err != nil {
		return "", err
	}
	return product.BinLocation, nil
}

func (s *Service) Stock(sku string) (int, error) {
	product, err := s.product(sku)
	if err != nil {
		return 0, err
	}
	return product.StockOnHand, nil
}

func (s *Service) product(sku string) (*catalog.Product, error) {
	product, ok := s.products.Find(sku)
	if !ok {
		return nil, fmt.Errorf("unknown sku %s", sku)
	}
	return product, nil
}
