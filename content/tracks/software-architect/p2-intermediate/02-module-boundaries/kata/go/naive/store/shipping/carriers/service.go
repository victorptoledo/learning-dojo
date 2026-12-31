// Package carriers picks a carrier by weight.
package carriers

import (
	"slices"

	"dojo/store/shipping"
)

// Service remembers what it shipped. Its zero value is ready to use.
type Service struct {
	shipments []shipping.Shipment
}

func (s *Service) Ship(orderID string, weightGrams int) shipping.Shipment {
	shipment := quote(orderID, weightGrams)
	s.shipments = append(s.shipments, shipment)
	return shipment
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
