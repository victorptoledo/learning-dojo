package dojo_test

import (
	"errors"
	"slices"
	"testing"

	"dojo/events"
)

var errBrokerDown = errors.New("broker down")

// system is a database with its service and relay, and a broker the test can take down.
type system struct {
	db         *events.Database
	service    *events.Service
	relay      *events.Relay
	received   []events.Event
	failsAfter int
}

func newSystem() *system {
	s := &system{db: events.NewDatabase(), failsAfter: 1000}
	s.service = events.NewService(s.db)
	s.relay = events.NewRelay(s.db, brokerFunc(func(event events.Event) error {
		if len(s.received) >= s.failsAfter {
			return errBrokerDown
		}
		s.received = append(s.received, event)
		return nil
	}))
	return s
}

func (s *system) place(t *testing.T, orderID, customerID string, cents int64) {
	t.Helper()
	if err := s.service.Place(orderID, customerID, cents); err != nil {
		t.Fatal(err)
	}
}

func (s *system) wantRelayed(t *testing.T, want int, wantErr error) {
	t.Helper()
	if got, err := s.relay.Relay(); got != want || !errors.Is(err, wantErr) {
		t.Errorf("Relay() = %d, %v; want %d, %v", got, err, want, wantErr)
	}
}

func placedEvent(orderID, customerID string, cents int64) events.Event {
	return events.Event{ID: "evt-" + orderID + "-placed", Type: events.OrderPlaced, OrderID: orderID, CustomerID: customerID, AmountCents: cents}
}

func TestAPlacedOrderWritesTheRowAndTheMessageTogether(t *testing.T) {
	s := newSystem()
	s.place(t, "o-1", "ada", 2500)
	if got, want := s.db.Orders()["o-1"], (events.OrderRow{OrderID: "o-1", CustomerID: "ada", AmountCents: 2500, Status: events.Placed}); got != want {
		t.Errorf("the row is %v, want %v", got, want)
	}
	if got, want := s.db.Outbox(), []events.OutboxMessage{{Event: placedEvent("o-1", "ada", 2500)}}; !slices.Equal(got, want) {
		t.Errorf("the outbox is %v, want %v", got, want)
	}
	if len(s.received) != 0 {
		t.Errorf("the broker received %v before the relay ran", s.received)
	}
}

func TestRefusedOrdersWriteNothing(t *testing.T) {
	s := newSystem()
	if err := s.service.Place("o-1", "ada", 0); err == nil {
		t.Error("an amount of 0 should be an error")
	}
	if len(s.db.Orders()) != 0 || len(s.db.Outbox()) != 0 {
		t.Errorf("a refused order wrote %v and %v", s.db.Orders(), s.db.Outbox())
	}
	s.place(t, "o-2", "ada", 100)
	if err := s.service.Place("o-2", "bob", 100); err == nil {
		t.Error("a duplicate order should be an error")
	}
	s.wantRelayed(t, 1, nil)
	if want := []events.Event{placedEvent("o-2", "ada", 100)}; !slices.Equal(s.received, want) {
		t.Errorf("the broker received %v, want %v", s.received, want)
	}
}

func TestCancellingWritesTheStatusAndTheMessageTogether(t *testing.T) {
	s := newSystem()
	s.place(t, "o-1", "ada", 2500)
	if err := s.service.Cancel("o-1"); err != nil {
		t.Fatal(err)
	}
	if got := s.db.Orders()["o-1"].Status; got != events.Cancelled {
		t.Errorf("the status is %q, want %q", got, events.Cancelled)
	}
	cancelled := events.Event{ID: "evt-o-1-cancelled", Type: events.OrderCancelled, OrderID: "o-1", CustomerID: "ada", AmountCents: 2500}
	want := []events.OutboxMessage{{Event: placedEvent("o-1", "ada", 2500)}, {Event: cancelled}}
	for _, orderID := range []string{"o-1", "o-9"} {
		if err := s.service.Cancel(orderID); err == nil {
			t.Errorf("Cancel(%s) should be an error", orderID)
		}
	}
	if got := s.db.Outbox(); !slices.Equal(got, want) {
		t.Errorf("the outbox is %v, want %v", got, want)
	}
}

func TestTheRelayPublishesInOrderAndMarksMessagesSent(t *testing.T) {
	s := newSystem()
	s.place(t, "o-1", "ada", 100)
	s.place(t, "o-2", "bob", 200)
	s.wantRelayed(t, 2, nil)
	want := []events.Event{placedEvent("o-1", "ada", 100), placedEvent("o-2", "bob", 200)}
	if !slices.Equal(s.received, want) {
		t.Errorf("the broker received %v, want %v", s.received, want)
	}
	s.wantRelayed(t, 0, nil)
	if len(s.received) != 2 {
		t.Errorf("a second relay published again: %v", s.received)
	}
}

func TestABrokerThatFailsHalfWayIsResumedLater(t *testing.T) {
	s := newSystem()
	for _, orderID := range []string{"o-1", "o-2", "o-3"} {
		s.place(t, orderID, "ada", 100)
	}
	s.failsAfter = 1
	s.wantRelayed(t, 1, errBrokerDown)
	for i, message := range s.db.Outbox() {
		if message.Sent != (i == 0) {
			t.Errorf("message %d has Sent = %v", i, message.Sent)
		}
	}
	s.failsAfter = 1000
	s.place(t, "o-4", "dee", 400)
	s.wantRelayed(t, 3, nil)
	var order []string
	for _, event := range s.received {
		order = append(order, event.OrderID)
	}
	if want := []string{"o-1", "o-2", "o-3", "o-4"}; !slices.Equal(order, want) {
		t.Errorf("published in the order %v, want %v", order, want)
	}
}
