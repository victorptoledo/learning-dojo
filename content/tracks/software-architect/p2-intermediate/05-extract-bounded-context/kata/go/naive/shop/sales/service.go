package sales

import (
	"fmt"
)

// Stock is what sales needs from whoever keeps the goods.
type Stock interface {
	// Reserve takes quantity off the shelf, or returns false and changes nothing.
	Reserve(sku string, quantity int) bool
}

type Service struct {
	products *Products
	stock    Stock
}

func NewService(products *Products, stock Stock) *Service {
	return &Service{products: products, stock: stock}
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
	s.products.Save(product)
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
	if !s.stock.Reserve(sku, quantity) {
		return Order{}, fmt.Errorf("out of stock: %s", sku)
	}
	return Order{OrderID: orderID, SKU: sku, Quantity: quantity, TotalCents: product.PriceCents * int64(quantity)}, nil
}

func (s *Service) product(sku string) (Product, error) {
	product, ok := s.products.Find(sku)
	if !ok {
		return Product{}, fmt.Errorf("unknown sku %s", sku)
	}
	return product, nil
}
