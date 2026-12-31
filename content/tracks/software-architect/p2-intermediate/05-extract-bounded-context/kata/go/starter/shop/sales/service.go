package sales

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

func (s *Service) Quote(sku string, quantity int) (Quote, error) {
	product, err := s.product(sku)
	if err != nil {
		return Quote{}, err
	}
	return Quote{SKU: sku, Quantity: quantity, TotalCents: product.PriceCents * int64(quantity)}, nil
}

func (s *Service) Reprice(sku string, priceCents int64) error {
	product, err := s.product(sku)
	if err != nil {
		return err
	}
	product.PriceCents = priceCents
	return nil
}

func (s *Service) PlaceOrder(orderID, sku string, quantity int) (Order, error) {
	if quantity < 1 {
		return Order{}, fmt.Errorf("bad quantity %d", quantity)
	}
	product, err := s.product(sku)
	if err != nil {
		return Order{}, err
	}
	if product.Discontinued {
		return Order{}, fmt.Errorf("not for sale: %s", sku)
	}
	if product.StockOnHand < quantity {
		return Order{}, fmt.Errorf("out of stock: %s", sku)
	}
	product.StockOnHand -= quantity
	return Order{OrderID: orderID, SKU: sku, Quantity: quantity, TotalCents: product.PriceCents * int64(quantity)}, nil
}

func (s *Service) product(sku string) (*catalog.Product, error) {
	product, ok := s.products.Find(sku)
	if !ok {
		return nil, fmt.Errorf("unknown sku %s", sku)
	}
	return product, nil
}
