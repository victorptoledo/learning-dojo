package dojo_test

import (
	"fmt"
	"slices"
	"testing"

	"dojo/travel"
	"dojo/travel/saga"
	"dojo/travel/suppliers"
	"dojo/travel/trip"
)

// outbox records everything a saga sends out.
type outbox struct {
	sent   []string
	events []trip.Event
	dead   []string
}

func (o *outbox) bus(command suppliers.Command) {
	o.sent = append(o.sent, fmt.Sprintf("%s %s %s", command.Action, command.TripID, command.Leg))
}

func (o *outbox) publish(event trip.Event) {
	o.events = append(o.events, event)
}

func (o *outbox) deadLetters(reply suppliers.Reply, reason string) {
	o.dead = append(o.dead, reply.MessageID+": "+reason)
}

func want[T comparable](t *testing.T, what string, got []T, want ...T) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("%s = %v, want %v", what, got, want)
	}
}

func handle(t *testing.T, s *saga.Saga, replies ...suppliers.Reply) {
	t.Helper()
	for _, reply := range replies {
		if err := s.Handle(reply); err != nil {
			t.Fatalf("Handle(%v) = %v", reply, err)
		}
	}
}

func start(t *testing.T, s *saga.Saga, tripID string, legs ...trip.Leg) {
	t.Helper()
	if err := s.Start(tripID, "Ada", legs...); err != nil {
		t.Fatal(err)
	}
}

func TestItReservesEveryLegInTurnAndConfirms(t *testing.T) {
	out := &outbox{}
	s := travel.New(out.bus, out.publish, out.deadLetters)
	start(t, s, "t1", trip.Flight, trip.Hotel)
	handle(t, s,
		suppliers.Reply{MessageID: "m1", TripID: "t1", Leg: trip.Flight, Reserved: true, Detail: "FL-9"},
		suppliers.Reply{MessageID: "m2", TripID: "t1", Leg: trip.Hotel, Reserved: true, Detail: "HT-4"})
	want(t, "sent", out.sent, "reserve t1 flight", "reserve t1 hotel")
	want(t, "events", out.events, trip.Event(trip.Confirmed{TripID: "t1"}))
}

func TestARefusalReleasesWhatWasReserved(t *testing.T) {
	out := &outbox{}
	s := travel.New(out.bus, out.publish, out.deadLetters)
	start(t, s, "t2", trip.Flight, trip.Hotel, trip.Car)
	handle(t, s,
		suppliers.Reply{MessageID: "m1", TripID: "t2", Leg: trip.Flight, Reserved: true, Detail: "FL-1"},
		suppliers.Reply{MessageID: "m2", TripID: "t2", Leg: trip.Hotel, Detail: "fully booked"})
	want(t, "sent", out.sent, "reserve t2 flight", "reserve t2 hotel", "release t2 flight")
	want(t, "events", out.events, trip.Event(trip.Cancelled{TripID: "t2", Reason: "hotel refused: fully booked"}))
}

func TestARepeatedReplyIsIgnored(t *testing.T) {
	out := &outbox{}
	s := travel.New(out.bus, out.publish, out.deadLetters)
	start(t, s, "t3", trip.Flight, trip.Car)
	flight := suppliers.Reply{MessageID: "m1", TripID: "t3", Leg: trip.Flight, Reserved: true, Detail: "FL-2"}
	handle(t, s, flight, flight)
	want(t, "sent", out.sent, "reserve t3 flight", "reserve t3 car")
	want(t, "dead letters", out.dead)
}
