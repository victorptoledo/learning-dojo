// Package saga books a trip leg by leg.
package saga

import (
	"slices"

	"dojo/travel/memory"
	"dojo/travel/suppliers"
	"dojo/travel/trip"
)

// Saga books a flight, a hotel and a car, one after the other.
type Saga struct {
	trips *memory.Trips
	bus   suppliers.CommandBus
}

func New(trips *memory.Trips, bus suppliers.CommandBus) *Saga {
	return &Saga{trips: trips, bus: bus}
}

func (s *Saga) Start(tripID, traveller string, legs ...trip.Leg) {
	s.trips.Save(&trip.Trip{
		ID: tripID, Traveller: traveller, Legs: legs, Confirmations: map[trip.Leg]string{}, Status: trip.Pending,
	})
	s.bus(suppliers.Command{Action: suppliers.Reserve, TripID: tripID, Leg: legs[0]})
}

func (s *Saga) Handle(reply suppliers.Reply) {
	found := s.trips.Find(reply.TripID)
	found.Apply(reply.Leg, reply.Reserved, reply.Detail)
	// When a supplier refuses, the trip is cancelled. What about the legs already reserved?
	if found.Status == trip.Pending {
		next := found.Legs[slices.Index(found.Legs, reply.Leg)+1]
		s.bus(suppliers.Command{Action: suppliers.Reserve, TripID: found.ID, Leg: next})
	}
}
