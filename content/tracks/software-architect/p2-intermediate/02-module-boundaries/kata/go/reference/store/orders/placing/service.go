// Package placing places orders.
package placing

import (
	"fmt"

	"dojo/store/catalog"
	"dojo/store/orders"
	"dojo/store/shipping"
)

type Service struct {
	catalog  catalog.Catalog
	shipping shipping.Shipping
}

func NewService(products catalog.Catalog, shipper shipping.Shipping) *Service {
	return &Service{catalog: products, shipping: shipper}
}

func (s *Service) Place(orderID string, quantities map[string]int) (orders.Confirmation, error) {
	var goods int64
	weight := 0
	for sku, quantity := range quantities {
		product, ok := s.catalog.Product(sku)
		if !ok {
			return orders.Confirmation{}, fmt.Errorf("unknown sku %s", sku)
		}
		if quantity <= 0 {
			return orders.Confirmation{}, fmt.Errorf("bad quantity for %s", sku)
		}
		goods += product.PriceCents * int64(quantity)
		weight += product.WeightGrams * quantity
	}
	shipment := s.shipping.Ship(orderID, weight)
	return orders.Confirmation{
		OrderID: orderID, GoodsCents: goods, Carrier: shipment.Carrier, ShippingCents: shipment.CostCents,
	}, nil
}
