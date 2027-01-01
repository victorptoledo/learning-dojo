// Package placing places orders.
package placing

import (
	"fmt"

	"dojo/store/catalog/rows"
	"dojo/store/orders"
	"dojo/store/orders/weights"
	"dojo/store/shipping/carriers"
)

type Service struct {
	products *rows.Table
	weights  *weights.Store
	shipping *carriers.Service
}

func NewService(products *rows.Table, store *weights.Store, shipper *carriers.Service) *Service {
	return &Service{products: products, weights: store, shipping: shipper}
}

func (s *Service) Place(orderID string, quantities map[string]int) (orders.Confirmation, error) {
	var goods int64
	weight := 0
	for sku, quantity := range quantities {
		product, ok := s.products.Find(sku)
		if !ok {
			return orders.Confirmation{}, fmt.Errorf("unknown sku %s", sku)
		}
		if quantity <= 0 {
			return orders.Confirmation{}, fmt.Errorf("bad quantity for %s", sku)
		}
		goods += product.PriceCents * int64(quantity)
		weight += product.WeightGrams * quantity
	}
	s.weights.Record(orderID, weight)
	shipment, err := s.shipping.Ship(orderID)
	if err != nil {
		return orders.Confirmation{}, err
	}
	return orders.Confirmation{
		OrderID: orderID, GoodsCents: goods, Carrier: shipment.Carrier, ShippingCents: shipment.CostCents,
	}, nil
}
