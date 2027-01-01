package dojo_test

import (
	"fmt"
	"math"
	"slices"
	"testing"

	"dojo/orders"
)

func wantLines(t *testing.T, order *orders.Order, want ...orders.OrderLine) {
	t.Helper()
	if got := order.Lines(); !slices.Equal(got, want) {
		t.Errorf("lines = %v, want %v", got, want)
	}
}

func wantOrder(t *testing.T, order *orders.Order, status orders.OrderStatus, total int64) {
	t.Helper()
	if order.Status() != status || order.Total() != money(t, total, "EUR") {
		t.Errorf("the order is %s with a total of %v, want %s and %d", order.Status(), order.Total(), status, total)
	}
}

func TestAnEmptyDraftTotalsZero(t *testing.T) {
	order := newOrder(t)
	wantOrder(t, order, orders.Draft, 0)
	wantEvents(t, order.PullEvents())
	if order.ID() != "o-1" || order.CustomerID() != "c-1" || order.Currency() != "EUR" {
		t.Errorf("the order is %s for %s in %s", order.ID(), order.CustomerID(), order.Currency())
	}
}

func TestTheSameSKUAddsUpAtTheSamePriceOnly(t *testing.T) {
	order := newOrder(t)
	addLine(t, order, "pen", 2, 150)
	addLine(t, order, "pen", 3, 150)
	wantError(t, order.AddLine("pen", 1, money(t, 160, "EUR")), "price changed for pen")
	wantLines(t, order, orders.OrderLine{SKU: "pen", Quantity: 5, UnitPrice: money(t, 150, "EUR")})
}

func TestBadLinesAreRefused(t *testing.T) {
	order := newOrder(t)
	wantError(t, order.AddLine("pen", 0, money(t, 150, "EUR")), "")
	wantError(t, order.AddLine("pen", 1, money(t, 150, "USD")), "")
	wantLines(t, order)
}

func TestAtMostTenSKUs(t *testing.T) {
	order := newOrder(t)
	for i := range 10 {
		addLine(t, order, fmt.Sprintf("sku-%d", i), 1, 100)
	}
	wantError(t, order.AddLine("sku-10", 1, money(t, 100, "EUR")), "an order has at most 10 lines")
	addLine(t, order, "sku-3", 1, 100)
	wantOrder(t, order, orders.Draft, 1100)
	if got := len(order.Lines()); got != 10 {
		t.Errorf("%d lines, want 10", got)
	}
}

func TestTheTotalLimitIsKeptAndARefusalChangesNothing(t *testing.T) {
	order := newOrder(t)
	addLine(t, order, "car", 1, 999_000)
	addLine(t, order, "pen", 10, 100)
	before := order.Lines()
	wantError(t, order.AddLine("pen", 1, money(t, 100, "EUR")), "order total above limit")
	wantError(t, order.AddLine("ink", 1, money(t, 1, "EUR")), "order total above limit")
	wantError(t, order.AddLine("ink", math.MaxInt, money(t, 2, "EUR")), "order total above limit")
	wantLines(t, order, before...)
	wantOrder(t, order, orders.Draft, 1_000_000)
}

func TestRemovingLines(t *testing.T) {
	order := newOrder(t)
	addLine(t, order, "pen", 1, 100)
	addLine(t, order, "ink", 1, 300)
	if err := order.RemoveLine("pen"); err != nil {
		t.Fatal(err)
	}
	wantLines(t, order, orders.OrderLine{SKU: "ink", Quantity: 1, UnitPrice: money(t, 300, "EUR")})
	wantError(t, order.RemoveLine("pen"), "")
}

func TestSubmittingRecordsTheTotalAndFreezesTheOrder(t *testing.T) {
	order := newOrder(t)
	wantError(t, order.Submit(), "an empty order cannot be submitted")
	addLine(t, order, "pen", 2, 100)
	if err := order.Submit(); err != nil {
		t.Fatal(err)
	}
	wantEvents(t, order.PullEvents(), orders.OrderSubmitted{OrderID: "o-1", CustomerID: "c-1", Total: money(t, 200, "EUR")})
	wantEvents(t, order.PullEvents())
	wantError(t, order.AddLine("ink", 1, money(t, 1, "EUR")), "order is submitted")
	wantError(t, order.RemoveLine("pen"), "order is submitted")
	wantError(t, order.Submit(), "order is submitted")
	wantLines(t, order, orders.OrderLine{SKU: "pen", Quantity: 2, UnitPrice: money(t, 100, "EUR")})
	wantOrder(t, order, orders.Submitted, 200)
}

func TestCancellingOnceFromDraftOrSubmitted(t *testing.T) {
	for _, submitted := range []bool{true, false} {
		order := newOrder(t)
		addLine(t, order, "pen", 1, 100)
		if submitted {
			if err := order.Submit(); err != nil {
				t.Fatal(err)
			}
			order.PullEvents()
		}
		if err := order.Cancel("changed my mind"); err != nil {
			t.Fatal(err)
		}
		wantOrder(t, order, orders.Cancelled, 100)
		wantEvents(t, order.PullEvents(), orders.OrderCancelled{OrderID: "o-1", Reason: "changed my mind"})
		wantError(t, order.Cancel("again"), "order is cancelled")
		wantEvents(t, order.PullEvents())
	}
}

func TestTheServiceLoadsCallsSavesAndPublishes(t *testing.T) {
	repository := orders.NewRepository()
	var published []orders.DomainEvent
	service := orders.NewService(repository, func(event orders.DomainEvent) { published = append(published, event) })
	for _, err := range []error{
		service.Create("o-9", "c-7", "EUR"),
		service.AddLine("o-9", "pen", 3, money(t, 100, "EUR")),
		service.Submit("o-9"),
		service.Cancel("o-9", "late"),
	} {
		if err != nil {
			t.Fatal(err)
		}
	}
	wantEvents(t, published,
		orders.OrderSubmitted{OrderID: "o-9", CustomerID: "c-7", Total: money(t, 300, "EUR")},
		orders.OrderCancelled{OrderID: "o-9", Reason: "late"})
	if saved, ok := repository.Find("o-9"); !ok || saved.Status() != orders.Cancelled {
		t.Error("the repository should hold the cancelled order")
	}
	wantError(t, service.Submit("nope"), "")
	wantError(t, service.Create(" ", "c-7", "EUR"), "")
}
