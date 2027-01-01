package trip

import (
	"errors"
	"fmt"
	"slices"
	"strings"
)

// ID identifies a trip.
type ID string

// Trip is the aggregate root: a trip owns its reservations and decides what must be released.
type Trip struct {
	id            ID
	traveller     string
	legs          []Leg
	confirmations map[Leg]string
	status        Status
	events        []Event
}

// New requests a trip. It starts pending.
func New(id ID, traveller string, legs ...Leg) (*Trip, error) {
	if blank(string(id)) || blank(traveller) {
		return nil, errors.New("a trip needs an id and a traveller")
	}
	if len(legs) == 0 {
		return nil, errors.New("a trip needs at least one leg")
	}
	for i, leg := range legs {
		if slices.Contains(legs[:i], leg) {
			return nil, fmt.Errorf("%s is requested twice", leg)
		}
	}
	return &Trip{
		id: id, traveller: traveller, legs: slices.Clone(legs), confirmations: map[Leg]string{}, status: Pending,
	}, nil
}

func (t *Trip) ID() ID            { return t.id }
func (t *Trip) Traveller() string { return t.traveller }
func (t *Trip) Status() Status    { return t.status }
func (t *Trip) Legs() []Leg       { return slices.Clone(t.legs) }

func (t *Trip) Confirmation(leg Leg) (string, bool) {
	code, ok := t.confirmations[leg]
	return code, ok
}

// NextLeg is the leg to reserve next, while the trip is pending.
func (t *Trip) NextLeg() (Leg, bool) {
	if t.status != Pending {
		return "", false
	}
	return t.legs[len(t.confirmations)], true
}

func (t *Trip) Reserved(leg Leg, confirmation string) error {
	next, ok := t.NextLeg()
	switch {
	case !ok:
		return t.notPending()
	case leg != next:
		return fmt.Errorf("expected %s, got %s", next, leg)
	case blank(confirmation):
		return errors.New("a confirmation is required")
	}
	t.confirmations[leg] = confirmation
	if len(t.confirmations) == len(t.legs) {
		t.status = Booked
		t.events = append(t.events, Confirmed{TripID: t.id})
	}
	return nil
}

// Cancel cancels the trip and returns the legs to release, the latest reservation first.
func (t *Trip) Cancel(reason string) ([]Leg, error) {
	if t.status != Pending {
		return nil, t.notPending()
	}
	if blank(reason) {
		return nil, errors.New("a reason is required")
	}
	t.status = CalledOff
	t.events = append(t.events, Cancelled{TripID: t.id, Reason: reason})
	toRelease := slices.Clone(t.legs[:len(t.confirmations)])
	slices.Reverse(toRelease)
	return toRelease, nil
}

// PullEvents returns the events recorded since the last call, and forgets them.
func (t *Trip) PullEvents() []Event {
	pulled := t.events
	t.events = nil
	return pulled
}

func (t *Trip) notPending() error {
	return fmt.Errorf("trip is %s", t.status)
}

func blank(text string) bool {
	return strings.TrimSpace(text) == ""
}
