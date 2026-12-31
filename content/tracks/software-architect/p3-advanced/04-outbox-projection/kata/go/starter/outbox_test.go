package dojo_test

import (
	"testing"

	"dojo/events"
)

// brokerFunc is a broker made of one function.
type brokerFunc func(events.Event) error

func (f brokerFunc) Publish(event events.Event) error { return f(event) }

func wantSummary(t *testing.T, projection *events.SummaryProjection, want events.CustomerSummary) {
	t.Helper()
	if got := projection.Summary(want.CustomerID); got != want {
		t.Errorf("Summary(%s) = %v, want %v", want.CustomerID, got, want)
	}
}

func TestAPlacedOrderReachesTheReadModelThroughTheRelay(t *testing.T) {
	db, projection := events.NewDatabase(), events.NewSummaryProjection()
	var published []events.Event
	relay := events.NewRelay(db, brokerFunc(func(event events.Event) error {
		published = append(published, event)
		projection.Apply(event)
		return nil
	}))
	if err := events.NewService(db).Place("o-1", "ada", 2500); err != nil {
		t.Fatal(err)
	}
	if len(published) != 0 {
		t.Errorf("published %v before the relay ran", published)
	}
	if count, err := relay.Relay(); count != 1 || err != nil {
		t.Errorf("Relay() = %d, %v; want 1", count, err)
	}
	wantSummary(t, projection, events.CustomerSummary{CustomerID: "ada", OpenOrders: 1, OpenAmountCents: 2500})
}
