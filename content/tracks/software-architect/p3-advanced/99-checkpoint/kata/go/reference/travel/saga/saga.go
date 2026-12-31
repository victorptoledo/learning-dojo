// Package saga books a trip leg by leg.
package saga

import (
	"fmt"

	"dojo/travel/suppliers"
	"dojo/travel/trip"
)

// Trips is where the saga keeps its trips.
type Trips interface {
	Save(*trip.Trip)
	Find(trip.ID) (*trip.Trip, bool)
}

// Saga is the orchestrator: it reserves the legs one by one, and when a supplier refuses or the
// traveller cancels, releases what was reserved, latest first. Replies arrive at least once.
type Saga struct {
	trips       Trips
	bus         suppliers.CommandBus
	publish     func(trip.Event)
	deadLetters suppliers.DeadLetterChannel
	processed   map[string]bool
}

func New(trips Trips, bus suppliers.CommandBus, publish func(trip.Event), deadLetters suppliers.DeadLetterChannel) *Saga {
	return &Saga{trips: trips, bus: bus, publish: publish, deadLetters: deadLetters, processed: map[string]bool{}}
}

func (s *Saga) Start(tripID, traveller string, legs ...trip.Leg) error {
	if _, exists := s.trips.Find(trip.ID(tripID)); exists {
		return fmt.Errorf("trip exists: %s", tripID)
	}
	requested, err := trip.New(trip.ID(tripID), traveller, legs...)
	if err != nil {
		return err
	}
	s.trips.Save(requested)
	s.reserveNext(requested)
	return nil
}

func (s *Saga) Cancel(tripID, reason string) error {
	found, ok := s.trips.Find(trip.ID(tripID))
	if !ok {
		return fmt.Errorf("unknown trip %s", tripID)
	}
	return s.cancel(found, reason)
}

func (s *Saga) Handle(reply suppliers.Reply) error {
	if s.processed[reply.MessageID] {
		return nil
	}
	s.processed[reply.MessageID] = true
	found, ok := s.trips.Find(trip.ID(reply.TripID))
	if !ok {
		s.deadLetters(reply, "unknown trip")
		return nil
	}
	switch found.Status() {
	case trip.Pending:
		return s.onPending(found, reply)
	case trip.CalledOff:
		s.onCancelled(found, reply)
	default:
		s.deadLetters(reply, "trip is confirmed")
	}
	return nil
}

func (s *Saga) onPending(found *trip.Trip, reply suppliers.Reply) error {
	if next, _ := found.NextLeg(); reply.Leg != next {
		s.deadLetters(reply, fmt.Sprintf("unexpected reply for %s", reply.Leg))
		return nil
	}
	if !reply.Reserved {
		return s.cancel(found, fmt.Sprintf("%s refused: %s", reply.Leg, reply.Detail))
	}
	if err := found.Reserved(reply.Leg, reply.Detail); err != nil {
		return err
	}
	s.trips.Save(found)
	s.reserveNext(found)
	s.publishEvents(found)
	return nil
}

// onCancelled releases a reservation that arrives after the cancellation: it would be orphaned.
func (s *Saga) onCancelled(found *trip.Trip, reply suppliers.Reply) {
	if _, confirmed := found.Confirmation(reply.Leg); reply.Reserved && !confirmed {
		s.bus(suppliers.Command{Action: suppliers.Release, TripID: reply.TripID, Leg: reply.Leg})
	}
}

func (s *Saga) cancel(found *trip.Trip, reason string) error {
	toRelease, err := found.Cancel(reason)
	if err != nil {
		return err
	}
	s.trips.Save(found)
	for _, leg := range toRelease {
		s.bus(suppliers.Command{Action: suppliers.Release, TripID: string(found.ID()), Leg: leg})
	}
	s.publishEvents(found)
	return nil
}

func (s *Saga) reserveNext(found *trip.Trip) {
	if leg, ok := found.NextLeg(); ok {
		s.bus(suppliers.Command{Action: suppliers.Reserve, TripID: string(found.ID()), Leg: leg})
	}
}

func (s *Saga) publishEvents(found *trip.Trip) {
	for _, event := range found.PullEvents() {
		s.publish(event)
	}
}
