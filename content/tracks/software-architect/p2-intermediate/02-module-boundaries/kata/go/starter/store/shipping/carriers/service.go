// Package carriers picks a carrier by weight.
package carriers

import (
	"fmt"
	"slices"

	"dojo/store/orders/weights"
	"dojo/store/shipping"
)

type Service struct {
	orders    *weights.Store
	shipments []shipping.Shipment
}

func NewService(orders *weights.Store) *Service {
	return &Service{orders: orders}
}

func (s *Service) Ship(orderID string) (shipping.Shipment, error) {
	weight, ok := s.orders.WeightOf(orderID)
	if !ok {
		return shipping.Shipment{}, fmt.Errorf("unknown order %s", orderID)
	}
	shipment := quote(orderID, weight)
	s.shipments = append(s.shipments, shipment)
	return shipment, nil
}

func (s *Service) Shipments() []shipping.Shipment {
	return slices.Clone(s.shipments)
}

func quote(orderID string, weightGrams int) shipping.Shipment {
	switch {
	case weightGrams <= 2_000:
		return shipping.Shipment{OrderID: orderID, Carrier: "letter", CostCents: 450}
	case weightGrams <= 20_000:
		return shipping.Shipment{OrderID: orderID, Carrier: "parcel", CostCents: 900}
	default:
		return shipping.Shipment{OrderID: orderID, Carrier: "freight", CostCents: 4000}
	}
}
