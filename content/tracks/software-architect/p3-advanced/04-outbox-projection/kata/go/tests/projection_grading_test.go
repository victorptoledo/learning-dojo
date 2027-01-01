package dojo_test

import (
	"testing"

	"dojo/events"
)

func TestAnUnknownCustomerHasNothingOpen(t *testing.T) {
	wantSummary(t, events.NewSummaryProjection(), events.CustomerSummary{CustomerID: "nobody"})
}

func TestPlacedAndCancelledOrdersAreCounted(t *testing.T) {
	projection := events.NewSummaryProjection()
	projection.Apply(events.Event{ID: "e1", Type: events.OrderPlaced, OrderID: "o-1", CustomerID: "ada", AmountCents: 100})
	projection.Apply(events.Event{ID: "e2", Type: events.OrderPlaced, OrderID: "o-2", CustomerID: "ada", AmountCents: 250})
	projection.Apply(events.Event{ID: "e3", Type: events.OrderPlaced, OrderID: "o-3", CustomerID: "bob", AmountCents: 900})
	projection.Apply(events.Event{ID: "e4", Type: events.OrderCancelled, OrderID: "o-1", CustomerID: "ada", AmountCents: 100})
	wantSummary(t, projection, events.CustomerSummary{CustomerID: "ada", OpenOrders: 1, OpenAmountCents: 250})
	wantSummary(t, projection, events.CustomerSummary{CustomerID: "bob", OpenOrders: 1, OpenAmountCents: 900})
}

func TestARedeliveredEventIsAppliedOnce(t *testing.T) {
	projection := events.NewSummaryProjection()
	placed := events.Event{ID: "e1", Type: events.OrderPlaced, OrderID: "o-1", CustomerID: "ada", AmountCents: 100}
	cancelled := events.Event{ID: "e2", Type: events.OrderCancelled, OrderID: "o-1", CustomerID: "ada", AmountCents: 100}
	projection.Apply(placed)
	projection.Apply(placed)
	wantSummary(t, projection, events.CustomerSummary{CustomerID: "ada", OpenOrders: 1, OpenAmountCents: 100})
	projection.Apply(cancelled)
	projection.Apply(cancelled)
	projection.Apply(placed)
	wantSummary(t, projection, events.CustomerSummary{CustomerID: "ada"})
}

func TestTheReadModelSurvivesABrokerThatRedeliversEverything(t *testing.T) {
	projection, db := events.NewSummaryProjection(), events.NewDatabase()
	service := events.NewService(db)
	relay := events.NewRelay(db, brokerFunc(func(event events.Event) error {
		projection.Apply(event)
		projection.Apply(event)
		return nil
	}))
	for _, step := range []func() error{
		func() error { return service.Place("o-1", "ada", 100) },
		func() error { return service.Place("o-2", "ada", 200) },
		func() error { _, err := relay.Relay(); return err },
		func() error { return service.Cancel("o-2") },
		func() error { _, err := relay.Relay(); return err },
	} {
		if err := step(); err != nil {
			t.Fatal(err)
		}
	}
	wantSummary(t, projection, events.CustomerSummary{CustomerID: "ada", OpenOrders: 1, OpenAmountCents: 100})
}
