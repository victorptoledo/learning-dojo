package outbox_test

import (
	"encoding/json"
	"fmt"
	"net/http"
	"slices"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"dojo/outbox"
)

var now = time.Date(2026, time.November, 14, 10, 0, 0, 0, time.UTC)

// system is an empty database and broker, and everything that uses them.
type system struct {
	t        *testing.T
	db       *outbox.Database
	broker   *outbox.FakeBroker
	relay    *outbox.OutboxRelay
	shipping *outbox.ShippingConsumer
	handler  http.Handler
}

func start(t *testing.T) system {
	db, broker := outbox.NewDatabase(), &outbox.FakeBroker{}
	return system{
		t: t, db: db, broker: broker,
		relay:    outbox.NewOutboxRelay(db, broker, func() time.Time { return now }),
		shipping: outbox.NewShippingConsumer(db),
		handler:  outbox.NewHandler(outbox.NewOrderService(db)),
	}
}

func (s system) post(customer string, cents int) answer {
	s.t.Helper()
	return send(s.t, s.handler, "POST", "/orders", fmt.Sprintf(`{"customer": %q, "totalCents": %d}`, customer, cents))
}

func (s system) place(customer string, cents int) int64 {
	s.t.Helper()
	id, _ := s.post(customer, cents).wantStatus(201).at("id").(float64)
	return int64(id)
}

func (s system) read() *outbox.Tables {
	var read *outbox.Tables
	s.db.Transaction(func(tables *outbox.Tables) error {
		read = tables
		return nil
	})
	return read
}

func (s system) publish(batchSize int, want outbox.RelayResult) {
	s.t.Helper()
	if got, err := s.relay.PublishPending(batchSize); err != nil || got != want {
		s.t.Errorf("PublishPending(%d) = %+v, %v, want %+v", batchSize, got, err, want)
	}
}

// wantPublished checks the order ids of the published messages.
func (s system) wantPublished(want ...int64) {
	s.t.Helper()
	got := []int64{}
	for _, message := range s.broker.Published {
		var payload struct{ OrderID int64 }
		if err := json.Unmarshal([]byte(message.Payload), &payload); err != nil {
			s.t.Fatalf("the payload %s is not JSON: %v", message.Payload, err)
		}
		got = append(got, payload.OrderID)
	}
	if !slices.Equal(got, want) {
		s.t.Errorf("published the orders %v, want %v", got, want)
	}
}

func (s system) handle(eventID, eventType, payload string, want bool) {
	s.t.Helper()
	if got, err := s.shipping.Handle(eventID, eventType, payload); err != nil || got != want {
		s.t.Errorf("Handle(%q, %q, %s) = %t, %v, want %t", eventID, eventType, payload, got, err, want)
	}
}

func (s system) wantShipments(want ...int64) {
	s.t.Helper()
	if got := s.read().Shipments(); !slices.Equal(got, want) {
		s.t.Errorf("shipments %v, want %v", got, want)
	}
}

func TestPlacingAnOrderWritesAnOutboxEventAndPublishesNothingYet(t *testing.T) {
	s := start(t)
	id := s.place("ada", 500)
	events := s.read().Events()
	if len(events) != 1 {
		t.Fatalf("%d events, want 1", len(events))
	}
	want := fmt.Sprintf(`{"orderId":%d,"customer":"ada","totalCents":500}`, id)
	if event := events[0]; event.Type != "OrderPlaced" || event.Payload != want || !event.PublishedAt.IsZero() {
		t.Errorf("event %+v, want an OrderPlaced with %s that is not published", event, want)
	}
	s.wantPublished() // publishing is the relay's job, after the commit
}

func TestThePayloadIsValidJSONForAnyCustomer(t *testing.T) {
	s := start(t)
	s.place(`Ada "the first"`, 100)
	var payload struct{ Customer string }
	if err := json.Unmarshal([]byte(s.read().Events()[0].Payload), &payload); err != nil || payload.Customer != `Ada "the first"` {
		t.Errorf("customer %q, %v", payload.Customer, err)
	}
}

func TestAFailedOrderLeavesNeitherTheOrderNorItsEvent(t *testing.T) {
	s := start(t)
	s.post("blocked", 100).wantStatus(422)
	if orders, events := s.read().Orders(), s.read().Events(); len(orders) != 0 || len(events) != 0 {
		t.Errorf("orders %v and events %v remain", orders, events)
	}
}

func TestOrdersAreValidated(t *testing.T) {
	s := start(t)
	s.post(" ", 100).wantStatus(400)
	s.post("ada", 0).wantStatus(400)
	if orders := s.read().Orders(); len(orders) != 0 {
		t.Errorf("orders %v, want none", orders)
	}
}

func TestTheRelayPublishesPendingEventsInOrderAndMarksThem(t *testing.T) {
	s := start(t)
	a, b, c := s.place("a", 100), s.place("b", 200), s.place("c", 300)
	s.publish(2, outbox.RelayResult{Published: 2})
	s.publish(10, outbox.RelayResult{Published: 1})
	s.publish(10, outbox.RelayResult{})
	s.wantPublished(a, b, c)
	for i, event := range s.read().Events() {
		if !event.PublishedAt.Equal(now) || event.EventID != s.broker.Published[i].EventID {
			t.Errorf("event %+v, want it published at %v with the id of %+v", event, now, s.broker.Published[i])
		}
	}
}

func TestABrokerFailureStopsTheRunKeepsTheOrderAndRetriesLater(t *testing.T) {
	s := start(t)
	x, y := s.place("x", 1), s.place("y", 2)
	s.broker.FailuresLeft = 1
	s.publish(10, outbox.RelayResult{Failed: true})
	if attempts := s.read().Events()[0].Attempts; attempts != 1 {
		t.Errorf("%d attempts, want 1", attempts)
	}
	s.wantPublished() // the second event must not overtake the first
	s.publish(10, outbox.RelayResult{Published: 2})
	s.wantPublished(x, y)
}

func TestAnEventThatKeepsFailingIsParkedAsDead(t *testing.T) {
	s := start(t)
	s.place("poison", 9)
	next := s.place("next", 10)
	s.broker.FailuresLeft = outbox.MaxAttempts
	for range outbox.MaxAttempts {
		s.publish(10, outbox.RelayResult{Failed: true})
	}
	if !s.read().Events()[0].Dead() {
		t.Error("the first event is not dead")
	}
	s.publish(10, outbox.RelayResult{Published: 1}) // the queue moves on past the dead event
	s.wantPublished(next)
}

func TestTheConsumerShipsEachOrderOnceEvenIfTheEventComesTwice(t *testing.T) {
	s := start(t)
	id := s.place("dup", 700)
	s.publish(10, outbox.RelayResult{Published: 1})
	message := s.broker.Published[0]
	s.handle(message.EventID, message.Type, message.Payload, true)
	s.handle(message.EventID, message.Type, message.Payload, false)
	s.wantShipments(id)
}

func TestOtherEventsAreIgnoredAndABadPayloadIsNotMarkedAsProcessed(t *testing.T) {
	s := start(t)
	s.handle("e-1", "OrderCancelled", `{"orderId":7}`, false)
	if _, err := s.shipping.Handle("e-1", "OrderPlaced", "{}"); err == nil {
		t.Error("a payload without an orderId is not an error")
	}
	s.wantShipments()
	s.handle("e-1", "OrderPlaced", `{"orderId":7}`, true)
	s.wantShipments(7)
}

func TestConcurrentDuplicateDeliveriesStillShipOnce(t *testing.T) {
	s := start(t)
	var processed atomic.Int32
	var group sync.WaitGroup
	for range 40 {
		group.Go(func() {
			if now, err := s.shipping.Handle("e-race", "OrderPlaced", `{"orderId":9}`); err == nil && now {
				processed.Add(1)
			}
		})
	}
	group.Wait()
	if processed.Load() != 1 {
		t.Errorf("%d deliveries were processed, want 1", processed.Load())
	}
	s.wantShipments(9)
}
