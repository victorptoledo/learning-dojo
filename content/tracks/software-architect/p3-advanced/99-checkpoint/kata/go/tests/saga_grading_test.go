package dojo_test

import (
	"testing"

	"dojo/travel/memory"
	"dojo/travel/saga"
	"dojo/travel/suppliers"
	"dojo/travel/trip"
)

// agency is a saga on trips the tests can look at, and everything it sent out.
type agency struct {
	outbox
	t     *testing.T
	trips *memory.Trips
	saga  *saga.Saga
}

func newAgency(t *testing.T) *agency {
	a := &agency{t: t, trips: memory.NewTrips()}
	a.saga = saga.New(a.trips, a.bus, a.publish, a.deadLetters)
	return a
}

// newAgencyWithTrip has started trip t1, with every leg.
func newAgencyWithTrip(t *testing.T) *agency {
	a := newAgency(t)
	start(t, a.saga, "t1", trip.Flight, trip.Hotel, trip.Car)
	return a
}

func (a *agency) reserved(messageID, tripID string, leg trip.Leg, code string) {
	a.t.Helper()
	handle(a.t, a.saga, suppliers.Reply{MessageID: messageID, TripID: tripID, Leg: leg, Reserved: true, Detail: code})
}

func (a *agency) refused(messageID, tripID string, leg trip.Leg, reason string) {
	a.t.Helper()
	handle(a.t, a.saga, suppliers.Reply{MessageID: messageID, TripID: tripID, Leg: leg, Detail: reason})
}

func (a *agency) cancel(tripID, reason string) {
	a.t.Helper()
	if err := a.saga.Cancel(tripID, reason); err != nil {
		a.t.Fatal(err)
	}
}

func (a *agency) wantStatus(tripID trip.ID, status trip.Status) {
	a.t.Helper()
	if saved, ok := a.trips.Find(tripID); !ok || saved.Status() != status {
		a.t.Errorf("trip %s should be saved and %s", tripID, status)
	}
}

func cancelled(tripID trip.ID, reason string) trip.Event {
	return trip.Cancelled{TripID: tripID, Reason: reason}
}

func TestStartSavesThePendingTripAndAsksForTheFirstLeg(t *testing.T) {
	a := newAgency(t)
	start(t, a.saga, "t1", trip.Hotel, trip.Car)
	a.wantStatus("t1", trip.Pending)
	want(t, "sent", a.sent, "reserve t1 hotel")
	want(t, "events", a.events)
}

func TestStartRefusesATripThatExistsOrIsInvalid(t *testing.T) {
	a := newAgency(t)
	start(t, a.saga, "t1", trip.Car)
	wantError(t, a.saga.Start("t1", "Grace", trip.Flight), "trip exists: t1")
	wantError(t, a.saga.Start("t2", "Grace"), "")
	want(t, "sent", a.sent, "reserve t1 car")
	if _, ok := a.trips.Find("t2"); ok {
		t.Error("a refused trip was saved")
	}
}

func TestTheHappyPathReservesInOrderAndConfirmsOnce(t *testing.T) {
	a := newAgencyWithTrip(t)
	a.reserved("m1", "t1", trip.Flight, "FL-1")
	a.reserved("m2", "t1", trip.Hotel, "HT-2")
	a.reserved("m3", "t1", trip.Car, "CR-3")
	want(t, "sent", a.sent, "reserve t1 flight", "reserve t1 hotel", "reserve t1 car")
	want(t, "events", a.events, trip.Event(trip.Confirmed{TripID: "t1"}))
	a.wantStatus("t1", trip.Booked)
}

func TestARefusedFirstLegCancelsWithoutReleases(t *testing.T) {
	a := newAgencyWithTrip(t)
	a.refused("m1", "t1", trip.Flight, "no seats")
	want(t, "sent", a.sent, "reserve t1 flight")
	want(t, "events", a.events, cancelled("t1", "flight refused: no seats"))
	a.wantStatus("t1", trip.CalledOff)
}

func TestARefusedLastLegReleasesTheOthersLatestFirst(t *testing.T) {
	a := newAgencyWithTrip(t)
	a.reserved("m1", "t1", trip.Flight, "FL-1")
	a.reserved("m2", "t1", trip.Hotel, "HT-2")
	a.refused("m3", "t1", trip.Car, "no cars")
	want(t, "releases", a.sent[3:], "release t1 hotel", "release t1 flight")
	want(t, "events", a.events, cancelled("t1", "car refused: no cars"))
}

func TestRepeatedRepliesAreProcessedOnce(t *testing.T) {
	a := newAgencyWithTrip(t)
	for range 2 {
		a.reserved("m1", "t1", trip.Flight, "FL-1")
	}
	for range 2 {
		a.refused("m2", "t1", trip.Hotel, "full")
	}
	want(t, "sent", a.sent, "reserve t1 flight", "reserve t1 hotel", "release t1 flight")
	want(t, "events", a.events, cancelled("t1", "hotel refused: full"))
	want(t, "dead letters", a.dead)
}

func TestAReplyForAnUnknownTripIsDeadLetteredOnce(t *testing.T) {
	a := newAgency(t)
	for range 2 {
		a.reserved("m9", "ghost", trip.Flight, "FL-1")
	}
	want(t, "dead letters", a.dead, "m9: unknown trip")
	want(t, "sent", a.sent)
}

func TestAReplyForTheWrongLegIsDeadLetteredAndChangesNothing(t *testing.T) {
	a := newAgencyWithTrip(t)
	a.reserved("m1", "t1", trip.Car, "CR-1")
	a.refused("m2", "t1", trip.Hotel, "full")
	want(t, "dead letters", a.dead, "m1: unexpected reply for car", "m2: unexpected reply for hotel")
	want(t, "sent", a.sent, "reserve t1 flight")
	want(t, "events", a.events)
	a.wantStatus("t1", trip.Pending)
}

func TestAReplyForAConfirmedTripIsDeadLettered(t *testing.T) {
	a := newAgency(t)
	start(t, a.saga, "t1", trip.Car)
	a.reserved("m1", "t1", trip.Car, "CR-1")
	a.reserved("m2", "t1", trip.Car, "CR-2")
	want(t, "dead letters", a.dead, "m2: trip is confirmed")
	want(t, "sent", a.sent, "reserve t1 car")
}

func TestAReservationThatArrivesAfterTheCancellationIsReleased(t *testing.T) {
	a := newAgencyWithTrip(t)
	a.reserved("m1", "t1", trip.Flight, "FL-1")
	a.cancel("t1", "changed plans")
	want(t, "sent", a.sent, "reserve t1 flight", "reserve t1 hotel", "release t1 flight")
	a.reserved("m2", "t1", trip.Hotel, "HT-2")
	want(t, "the last command", a.sent[3:], "release t1 hotel")
	want(t, "events", a.events, cancelled("t1", "changed plans"))
	want(t, "dead letters", a.dead)
}

func TestALateRefusalOrAnAlreadyReleasedLegDoesNothing(t *testing.T) {
	a := newAgencyWithTrip(t)
	a.reserved("m1", "t1", trip.Flight, "FL-1")
	a.cancel("t1", "changed plans")
	before := len(a.sent)
	a.refused("m2", "t1", trip.Hotel, "full")
	a.reserved("m3", "t1", trip.Flight, "FL-1")
	want(t, "late commands", a.sent[before:])
	want(t, "dead letters", a.dead)
}

func TestCancellingAnUnknownOrConfirmedTripIsRefused(t *testing.T) {
	a := newAgency(t)
	wantError(t, a.saga.Cancel("nope", "x"), "unknown trip nope")
	start(t, a.saga, "t1", trip.Car)
	a.reserved("m1", "t1", trip.Car, "CR-1")
	wantError(t, a.saga.Cancel("t1", "too late"), "trip is confirmed")
	want(t, "sent", a.sent, "reserve t1 car")
	want(t, "events", a.events, trip.Event(trip.Confirmed{TripID: "t1"}))
}

func TestTripsAreIndependent(t *testing.T) {
	a := newAgency(t)
	start(t, a.saga, "a", trip.Flight, trip.Car)
	start(t, a.saga, "b", trip.Flight, trip.Car)
	a.reserved("m1", "a", trip.Flight, "FL-1")
	a.refused("m2", "b", trip.Flight, "no seats")
	a.reserved("m3", "a", trip.Car, "CR-1")
	a.wantStatus("a", trip.Booked)
	a.wantStatus("b", trip.CalledOff)
	want(t, "events", a.events, cancelled("b", "flight refused: no seats"), trip.Event(trip.Confirmed{TripID: "a"}))
}
