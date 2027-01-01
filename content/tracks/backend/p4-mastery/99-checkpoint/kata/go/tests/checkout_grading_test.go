package checkout_test

import (
	"encoding/json"
	"errors"
	"fmt"
	"maps"
	"net/http"
	"slices"
	"testing"

	"dojo/checkout"
)

// shop has empty tables, fresh fake services and the flag off.
type shop struct {
	t         *testing.T
	orders    *checkout.Orders
	sagas     *checkout.SagaStore
	inventory *checkout.FakeInventory
	payments  *checkout.FakePayments
	shipping  *checkout.FakeShipping
	flags     *checkout.FlagStore
	rollout   *checkout.Rollout
	saga      *checkout.CheckoutSaga
	legacy    *checkout.LegacyCheckout
	api       http.Handler
}

func openShop(t *testing.T) *shop {
	s := &shop{
		t: t, orders: checkout.NewOrders(), sagas: checkout.NewSagaStore(), flags: checkout.NewFlagStore(),
		inventory: checkout.NewFakeInventory(), payments: checkout.NewFakePayments(), shipping: checkout.NewFakeShipping(),
	}
	s.rollout = checkout.NewRollout(s.flags)
	s.saga = checkout.NewCheckoutSaga(s.orders, s.sagas, s.inventory, s.payments, s.shipping)
	s.legacy = checkout.NewLegacyCheckout(s.orders)
	s.api = checkout.NewHandler(s.rollout, s.saga, s.legacy, s.orders)
	return s
}

func request(sku string, quantity int, address string) checkout.CheckoutRequest {
	return checkout.CheckoutRequest{
		CustomerName: "Ada Lovelace", SKU: sku, Quantity: quantity, TotalCents: 2500 * int64(quantity), Address: address,
	}
}

// start runs a checkout that must not crash, and checks its result.
func (s *shop) start(request checkout.CheckoutRequest, status checkout.OrderStatus, reason string) checkout.CheckoutResult {
	s.t.Helper()
	result, err := s.saga.Start(s.t.Context(), request)
	if err != nil {
		s.t.Fatal(err)
	}
	if result.Status != status || result.Reason != reason || result.Path != "saga" {
		s.t.Errorf("result %+v, want %s %q by the saga", result, status, reason)
	}
	s.wantOrder(result.OrderID, status, reason)
	return result
}

// crash runs a checkout that must end with ErrCrash.
func (s *shop) crash(request checkout.CheckoutRequest) {
	s.t.Helper()
	if _, err := s.saga.Start(s.t.Context(), request); !errors.Is(err, checkout.ErrCrash) {
		s.t.Fatalf("error %v, want ErrCrash", err)
	}
}

func (s *shop) wantResumed(want int) {
	s.t.Helper()
	if got, err := s.saga.ResumeStuck(s.t.Context()); got != want || err != nil {
		s.t.Errorf("ResumeStuck = %d, %v, want %d", got, err, want)
	}
}

func (s *shop) wantSaga(step checkout.SagaStep) checkout.Saga {
	s.t.Helper()
	sagas := s.sagas.All()
	if len(sagas) != 1 {
		s.t.Fatalf("%d sagas, want one for each checkout", len(sagas))
	}
	if sagas[0].Step != step {
		s.t.Errorf("the saga is at %s, want %s", sagas[0].Step, step)
	}
	return sagas[0]
}

func (s *shop) wantOrder(id int64, status checkout.OrderStatus, reason string) {
	s.t.Helper()
	if order, ok := s.orders.Find(id); !ok || order.Status != status || order.Reason != reason {
		s.t.Errorf("order %+v, want %s %q", order, status, reason)
	}
}

// wantState checks the stock of a product, the money kept and the number of shipments.
func (s *shop) wantState(sku string, stock int, cents int64, shipments int) {
	s.t.Helper()
	if got := s.inventory.Stock[sku]; got != stock {
		s.t.Errorf("stock of %s: %d, want %d", sku, got, stock)
	}
	if got := s.payments.CapturedCents(); got != cents {
		s.t.Errorf("%d cents kept, want %d", got, cents)
	}
	if got := len(s.shipping.Scheduled); got != shipments {
		s.t.Errorf("%d shipments, want %d", got, shipments)
	}
}

func (s *shop) wantCharges(want int) {
	s.t.Helper()
	if s.payments.Calls != want {
		s.t.Errorf("Charge was called %d times, want %d", s.payments.Calls, want)
	}
}

// customer is the new column of an order, or "nil".
func (s *shop) customer(id int64) string {
	order, _ := s.orders.Find(id)
	if order.Customer == nil {
		return "nil"
	}
	return *order.Customer
}

// The saga

func TestACheckoutReservesChargesShipsAndConfirms(t *testing.T) {
	s := openShop(t)
	result := s.start(request("BOOK", 3, "1 Main St"), checkout.Confirmed, "")
	saga := s.wantSaga(checkout.Done)
	if saga.OrderID != result.OrderID {
		t.Errorf("the saga is for order %d, want %d", saga.OrderID, result.OrderID)
	}
	s.wantState("BOOK", 97, 7500, 1)
	if s.shipping.Scheduled[saga.ID] != "1 Main St" {
		t.Errorf("shipments %v: every service gets the id of the saga as its key", s.shipping.Scheduled)
	}
	order, _ := s.orders.Find(result.OrderID)
	if order.CustomerName != "Ada Lovelace" || s.customer(order.ID) != "Ada Lovelace" {
		t.Errorf("columns %q and %q: the new code writes both", order.CustomerName, s.customer(order.ID))
	}
}

func TestOutOfStockCancelsWithoutCharging(t *testing.T) {
	s := openShop(t)
	s.start(request("LAMP", 3, "1 Main St"), checkout.Cancelled, "out of stock")
	s.wantSaga(checkout.Compensated)
	s.wantCharges(0)
	s.wantState("LAMP", 2, 0, 0)
}

func TestADeclinedCardReleasesTheStock(t *testing.T) {
	s := openShop(t)
	s.payments.DeclineNext = true
	s.start(request("LAMP", 2, "1 Main St"), checkout.Cancelled, "card declined")
	s.wantState("LAMP", 2, 0, 0)
}

func TestAnUndeliverableAddressRefundsAndReleases(t *testing.T) {
	s := openShop(t)
	s.start(request("BOOK", 1, "7 Coral Way, Atlantis"), checkout.Cancelled, "undeliverable")
	saga := s.wantSaga(checkout.Compensated)
	if !s.payments.Refunded[saga.ID] || saga.FailedAt != checkout.Shipping {
		t.Errorf("refunds %v, failed at %s, want a refund after a failure at SHIPPING", s.payments.Refunded, saga.FailedAt)
	}
	s.wantState("BOOK", 100, 0, 0)
}

func TestACrashAfterTheChargeResumesWithoutChargingTwice(t *testing.T) {
	s := openShop(t)
	s.payments.CrashAfterNextCharge = true
	s.crash(request("BOOK", 1, "1 Main St"))
	saga := s.wantSaga(checkout.Charging) // each step is saved on its own
	s.wantOrder(saga.OrderID, checkout.Pending, "")

	s.wantResumed(1)
	s.wantCharges(2) // the charge is sent again with the same key, and the service charges once
	s.wantState("BOOK", 99, 2500, 1)
	s.wantOrder(saga.OrderID, checkout.Confirmed, "")
	s.wantSaga(checkout.Done)
	s.wantResumed(0)
}

func TestACrashWhileCompensatingIsFinishedByTheNextRun(t *testing.T) {
	s := openShop(t)
	s.inventory.CrashOnNextRelease = true
	s.crash(request("BOOK", 4, "Atlantis"))
	saga := s.wantSaga(checkout.Compensating)
	if saga.Reason != "undeliverable" {
		t.Errorf("reason %q, want undeliverable", saga.Reason)
	}

	s.wantResumed(1)
	s.wantState("BOOK", 100, 0, 0) // the stock comes back exactly once
	s.wantOrder(saga.OrderID, checkout.Cancelled, "undeliverable")
	s.wantSaga(checkout.Compensated)
}

func TestResumingAFinishedSagaOnlyReportsIt(t *testing.T) {
	s := openShop(t)
	first := s.start(request("BOOK", 1, "1 Main St"), checkout.Confirmed, "")
	again, err := s.saga.Resume(t.Context(), s.wantSaga(checkout.Done).ID)
	if again != first || err != nil {
		t.Errorf("Resume = %+v, %v, want %+v", again, err, first)
	}
	s.wantCharges(1)
	s.wantState("BOOK", 99, 2500, 1)
}

// Expand and contract

func TestTheMonolithWritesBothColumnsToo(t *testing.T) {
	s := openShop(t)
	result := s.legacy.Checkout(request("BOOK", 1, "1 Main St"))
	if result.Path != "legacy" {
		t.Errorf("path %q, want legacy", result.Path)
	}
	if order, _ := s.orders.Find(result.OrderID); order.CustomerName != "Ada Lovelace" || s.customer(order.ID) != "Ada Lovelace" {
		t.Errorf("columns %q and %q, want both", order.CustomerName, s.customer(order.ID))
	}
}

func (s *shop) oldRow(customerName string) int64 {
	return s.orders.Add(request("BOOK", 1, "1 Main St"), customerName, nil, checkout.Confirmed)
}

func (s *shop) newRow(customerName, customer string) int64 {
	return s.orders.Add(request("BOOK", 1, "1 Main St"), customerName, &customer, checkout.Confirmed)
}

func TestTheBackfillCopiesOldRowsInBatchesAndNeverOverwrites(t *testing.T) {
	s := openShop(t)
	backfill := checkout.NewOrderBackfill(s.orders)
	var old []int64
	for _, name := range []string{"A", "B", "C"} {
		old = append(old, s.oldRow(name))
	}
	both := s.newRow("Old Name", "New Name")
	old = append(old, s.oldRow("D"), s.oldRow("E"))

	for _, step := range []struct {
		changed, remaining int
		customers          []string
	}{
		{2, 3, []string{"A", "B", "nil", "nil", "nil"}}, // lowest ids first
		{2, 1, []string{"A", "B", "C", "D", "nil"}},
		{1, 0, []string{"A", "B", "C", "D", "E"}},
		{0, 0, []string{"A", "B", "C", "D", "E"}},
	} {
		if before := backfill.Remaining(); before != step.changed+step.remaining {
			t.Errorf("%d rows remain before the batch, want %d", before, step.changed+step.remaining)
		}
		if changed := backfill.RunBatch(2); changed != step.changed {
			t.Errorf("RunBatch(2) = %d, want %d", changed, step.changed)
		}
		var customers []string
		for _, id := range old {
			customers = append(customers, s.customer(id))
		}
		if !slices.Equal(customers, step.customers) {
			t.Errorf("customers %v, want %v", customers, step.customers)
		}
	}
	if got := s.customer(both); got != "New Name" {
		t.Errorf("the backfill changed New Name to %s", got)
	}
}

func TestReadsPreferTheNewColumnAndFallBackToTheOldOne(t *testing.T) {
	s := openShop(t)
	notYet, both := s.oldRow("Grace Hopper"), s.newRow("Old Name", "New Name")
	send(t, s.api, "GET", fmt.Sprintf("/orders/%d", notYet), "").wantStatus(200).
		want("Grace Hopper", "customer").want("CONFIRMED", "status")
	send(t, s.api, "GET", fmt.Sprintf("/orders/%d", both), "").wantStatus(200).want("New Name", "customer")
	send(t, s.api, "GET", "/orders/999999", "").wantStatus(404)
}

// Feature flags

func TestTheBucketOfAUserDecides(t *testing.T) {
	s := openShop(t)
	for user, bucket := range map[string]int{"ada": 4, "bob": 44, "carol": 91, "josé": 0, "李雷": 66} {
		s.flags.Set("new-search", bucket)
		if s.rollout.Enabled("new-search", user) {
			t.Errorf("%s has the flag at %d%%", user, bucket)
		}
		s.flags.Set("new-search", bucket+1)
		if !s.rollout.Enabled("new-search", user) {
			t.Errorf("%s does not have the flag at %d%%", user, bucket+1)
		}
	}
}

func TestRaisingThePercentageOnlyAddsUsers(t *testing.T) {
	s := openShop(t)
	enabled := func(percent int) map[string]bool {
		s.flags.Set("new-search", percent)
		users := map[string]bool{}
		for i := range 1000 {
			if user := fmt.Sprintf("user-%d", i); s.rollout.Enabled("new-search", user) {
				users[user] = true
			}
		}
		return users
	}
	quarter, half := enabled(25), enabled(50)
	if len(quarter) != 271 || len(half) != 533 {
		t.Errorf("%d and %d users, want 271 and 533", len(quarter), len(half))
	}
	for user := range quarter {
		if !half[user] {
			t.Errorf("%s lost the flag", user)
		}
	}
	if !maps.Equal(enabled(25), quarter) {
		t.Error("the same users get another answer")
	}
}

func TestTheAllowListTheKillSwitchAndAnUnknownFlag(t *testing.T) {
	s := openShop(t)
	wantEnabled := func(flag, user string, want bool) {
		t.Helper()
		if got := s.rollout.Enabled(flag, user); got != want {
			t.Errorf("Enabled(%q, %q) = %t", flag, user, got)
		}
	}
	s.flags.Set("beta", 0, "ada")
	wantEnabled("beta", "ada", true)
	wantEnabled("beta", "bob", false)
	s.flags.Set("beta", 100)
	wantEnabled("beta", "bob", true)
	s.flags.Set("beta", 0)
	for i := range 200 {
		wantEnabled("beta", fmt.Sprintf("user-%d", i), false)
	}
	wantEnabled("no-such-flag", "ada", false)
}

// The endpoint

func TestTheEndpointRoutesByFlagAndReportsACancelledCheckout(t *testing.T) {
	s := openShop(t)
	s.flags.Set(checkout.SagaCheckout, 0, "ada")
	post := func(body checkout.CheckoutRequest, headers ...string) answer {
		text, err := json.Marshal(body)
		if err != nil {
			t.Fatal(err)
		}
		return send(t, s.api, "POST", "/checkout", string(text), headers...)
	}

	cancelled := post(request("LAMP", 5, "1 Main St"), "X-User", "ada").wantStatus(422).
		want("CANCELLED", "status").want("out of stock", "reason").want("saga", "path")
	send(t, s.api, "GET", fmt.Sprintf("/orders/%v", cancelled.at("orderId")), "").wantStatus(200).
		want("out of stock", "reason")

	post(request("BOOK", 1, "1 Main St"), "X-User", "bob").wantStatus(201).want("legacy", "path")
	s.wantSaga(checkout.Compensated) // only the user in the rollout went through the saga

	post(request("BOOK", 0, "1 Main St"), "X-User", "bob").wantStatus(400)
	post(request("BOOK", 1, " "), "X-User", "ada").wantStatus(400)
	post(request("BOOK", 1, "1 Main St")).wantStatus(400)
}
