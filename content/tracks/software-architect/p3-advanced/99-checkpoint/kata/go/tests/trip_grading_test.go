package dojo_test

import (
	"reflect"
	"testing"

	"dojo/travel/trip"
)

func newTrip(t *testing.T, legs ...trip.Leg) *trip.Trip {
	t.Helper()
	requested, err := trip.New("t-1", "Ada", legs...)
	if err != nil {
		t.Fatal(err)
	}
	return requested
}

func reserve(t *testing.T, on *trip.Trip, leg trip.Leg, code string) {
	t.Helper()
	if err := on.Reserved(leg, code); err != nil {
		t.Fatalf("Reserved(%s) = %v", leg, err)
	}
}

func wantTrip(t *testing.T, on *trip.Trip, status trip.Status, next trip.Leg) {
	t.Helper()
	if got, ok := on.NextLeg(); on.Status() != status || got != next || ok != (next != "") {
		t.Errorf("the trip is %s with next leg %q (%v), want %s and %q", on.Status(), got, ok, status, next)
	}
}

func wantError(t *testing.T, err error, message string) {
	t.Helper()
	if err == nil || message != "" && err.Error() != message {
		t.Errorf("error = %v, want %q", err, message)
	}
}

func TestTheTripHasNoExportedFields(t *testing.T) {
	for _, field := range reflect.VisibleFields(reflect.TypeFor[trip.Trip]()) {
		if field.IsExported() {
			t.Errorf("the field %s of Trip is exported", field.Name)
		}
	}
}

func TestARequestNeedsAnIDATravellerAndDistinctLegs(t *testing.T) {
	for _, c := range []struct {
		id        trip.ID
		traveller string
		legs      []trip.Leg
	}{
		{" ", "Ada", []trip.Leg{trip.Car}}, {"t-1", " ", []trip.Leg{trip.Car}}, {"t-1", "Ada", nil},
		{"t-1", "Ada", []trip.Leg{trip.Car, trip.Car}},
	} {
		if _, err := trip.New(c.id, c.traveller, c.legs...); err == nil {
			t.Errorf("New(%q, %q, %v) should be an error", c.id, c.traveller, c.legs)
		}
	}
}

func TestANewTripIsPendingAndWaitsForItsFirstLeg(t *testing.T) {
	requested := newTrip(t, trip.Hotel, trip.Flight)
	wantTrip(t, requested, trip.Pending, trip.Hotel)
	want(t, "legs", requested.Legs(), trip.Hotel, trip.Flight)
	want(t, "events", requested.PullEvents())
	if requested.ID() != "t-1" || requested.Traveller() != "Ada" {
		t.Errorf("the trip is %s for %s", requested.ID(), requested.Traveller())
	}
}

func TestTheRequestedLegsCannotBeChangedFromOutside(t *testing.T) {
	legs := []trip.Leg{trip.Flight}
	requested := newTrip(t, legs...)
	legs[0] = trip.Car
	requested.Legs()[0] = trip.Hotel
	want(t, "legs", requested.Legs(), trip.Flight)
}

func TestReservingTheLastLegConfirmsTheTripOnce(t *testing.T) {
	requested := newTrip(t, trip.Flight, trip.Car)
	reserve(t, requested, trip.Flight, "FL-1")
	wantTrip(t, requested, trip.Pending, trip.Car)
	want(t, "events", requested.PullEvents())
	reserve(t, requested, trip.Car, "CR-7")
	wantTrip(t, requested, trip.Booked, "")
	if code, ok := requested.Confirmation(trip.Car); !ok || code != "CR-7" {
		t.Errorf("Confirmation(car) = %q, %v", code, ok)
	}
	want(t, "events", requested.PullEvents(), trip.Event(trip.Confirmed{TripID: "t-1"}))
	want(t, "events", requested.PullEvents())
}

func TestOnlyTheNextLegCanBeReservedAndARefusalChangesNothing(t *testing.T) {
	requested := newTrip(t, trip.Flight, trip.Hotel, trip.Car)
	wantError(t, requested.Reserved(trip.Hotel, "HT-1"), "expected flight, got hotel")
	wantError(t, requested.Reserved(trip.Flight, " "), "")
	for _, leg := range []trip.Leg{trip.Flight, trip.Hotel} {
		if code, ok := requested.Confirmation(leg); ok {
			t.Errorf("Confirmation(%s) = %q, want none", leg, code)
		}
	}
	wantTrip(t, requested, trip.Pending, trip.Flight)
}

func TestCancellingReturnsTheReservedLegsLatestFirst(t *testing.T) {
	requested := newTrip(t, trip.Flight, trip.Hotel, trip.Car)
	reserve(t, requested, trip.Flight, "FL-1")
	reserve(t, requested, trip.Hotel, "HT-2")
	legs, err := requested.Cancel("changed plans")
	if err != nil {
		t.Fatal(err)
	}
	want(t, "legs to release", legs, trip.Hotel, trip.Flight)
	want(t, "legs", requested.Legs(), trip.Flight, trip.Hotel, trip.Car)
	wantTrip(t, requested, trip.CalledOff, "")
	want(t, "events", requested.PullEvents(), trip.Event(trip.Cancelled{TripID: "t-1", Reason: "changed plans"}))
}

func TestOnlyAPendingTripAcceptsCommands(t *testing.T) {
	booked := newTrip(t, trip.Car)
	reserve(t, booked, trip.Car, "CR-1")
	_, err := booked.Cancel("too late")
	wantError(t, err, "trip is confirmed")
	off := newTrip(t, trip.Flight)
	if legs, err := off.Cancel("sick"); err != nil || len(legs) != 0 {
		t.Errorf("Cancel = %v, %v; want nothing to release", legs, err)
	}
	off.PullEvents()
	wantError(t, off.Reserved(trip.Flight, "FL-1"), "trip is cancelled")
	_, err = off.Cancel("twice")
	wantError(t, err, "trip is cancelled")
	want(t, "events", off.PullEvents())
}

func TestACancellationNeedsAReason(t *testing.T) {
	requested := newTrip(t, trip.Flight)
	_, err := requested.Cancel(" ")
	wantError(t, err, "")
	wantTrip(t, requested, trip.Pending, trip.Flight)
}
