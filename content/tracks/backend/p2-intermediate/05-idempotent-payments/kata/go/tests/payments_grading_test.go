package payments_test

import (
	"fmt"
	"net/http"
	"strings"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"dojo/payments"
)

func serve(gateway payments.PaymentGateway) http.Handler {
	return payments.NewHandler(payments.NewPaymentService(gateway, payments.NewPaymentStore()))
}

func pay(t *testing.T, handler http.Handler, key, account string, cents int) answer {
	t.Helper()
	body := fmt.Sprintf(`{"account": %q, "amountCents": %d}`, account, cents)
	if key == "" {
		return send(t, handler, "POST", "/payments", body)
	}
	return send(t, handler, "POST", "/payments", body, "Idempotency-Key", key)
}

func wantCharges(t *testing.T, gateway *payments.FakeGateway, want int64) {
	t.Helper()
	if got := gateway.Charges(); got != want {
		t.Errorf("%d charges, want %d", got, want)
	}
}

func TestAFirstRequestChargesOnceAndCreatesThePayment(t *testing.T) {
	gateway := &payments.FakeGateway{}
	created := pay(t, serve(gateway), "key-first", "acct-1", 2500).wantStatus(201).
		wantHeader("Idempotent-Replayed", "false").want(2500, "amountCents").want("ch_1", "chargeId")
	if location := created.Header().Get("Location"); !strings.HasSuffix(location, fmt.Sprintf("/payments/%v", created.at("id"))) {
		t.Errorf("Location: %q does not point to the payment", location)
	}
	wantCharges(t, gateway, 1)
}

func TestARetryWithTheSameKeyReplaysWithoutChargingAgain(t *testing.T) {
	gateway := &payments.FakeGateway{}
	handler := serve(gateway)
	first := pay(t, handler, "key-retry", "acct-2", 4000).wantStatus(201)
	pay(t, handler, "key-retry", "acct-2", 4000).wantStatus(201).
		wantHeader("Idempotent-Replayed", "true").want(first.json())
	wantCharges(t, gateway, 1)
}

func TestReusingAKeyForAnotherRequestIs422(t *testing.T) {
	gateway := &payments.FakeGateway{}
	handler := serve(gateway)
	pay(t, handler, "key-reuse", "acct-3", 1000).wantStatus(201)
	pay(t, handler, "key-reuse", "acct-3", 9999).wantStatus(422).
		want("this Idempotency-Key was used for a different request", "detail")
	pay(t, handler, "key-reuse", "acct-4", 1000).wantStatus(422)
	wantCharges(t, gateway, 1)
}

func TestDifferentKeysAreDifferentPayments(t *testing.T) {
	gateway := &payments.FakeGateway{}
	handler := serve(gateway)
	a := pay(t, handler, "key-a", "acct-4", 500).wantStatus(201)
	b := pay(t, handler, "key-b", "acct-4", 500).wantStatus(201)
	if a.at("id") == b.at("id") {
		t.Errorf("both payments have the id %v", a.at("id"))
	}
	wantCharges(t, gateway, 2)
}

func TestADeclinedChargeIs402AndReplaysAs402WithoutCharging(t *testing.T) {
	gateway := &payments.FakeGateway{}
	handler := serve(gateway)
	for range 2 {
		pay(t, handler, "key-declined", "acct-5", 1013).wantStatus(402).want("card declined for acct-5", "detail")
	}
	wantCharges(t, gateway, 1)
}

func TestTheKeyIsRequiredAndTheBodyValidated(t *testing.T) {
	gateway := &payments.FakeGateway{}
	handler := serve(gateway)
	pay(t, handler, "", "acct-6", 100).wantStatus(400)
	pay(t, handler, " ", "acct-6", 100).wantStatus(400)
	pay(t, handler, "key-invalid", " ", 100).wantStatus(400)
	pay(t, handler, "key-invalid", "acct-6", -5).wantStatus(400)
	wantCharges(t, gateway, 0)
}

// blockedGateway charges only once the test lets it.
type blockedGateway struct {
	started, release chan struct{}
}

func (g blockedGateway) Charge(string, int64) (string, error) {
	g.started <- struct{}{}
	<-g.release
	return "ch_late", nil
}

func TestWhileTheFirstRequestRunsARepeatIs409AndAnotherRequest422(t *testing.T) {
	gateway := blockedGateway{started: make(chan struct{}, 10), release: make(chan struct{})}
	handler := serve(gateway)
	first := make(chan answer, 1)
	go func() { first <- pay(t, handler, "key-slow", "acct-8", 800) }()
	select {
	case <-gateway.started:
	case <-first:
		t.Fatal("the first request did not reach the gateway")
	}
	timeout := time.AfterFunc(5*time.Second, func() { close(gateway.release) })
	repeat, other := pay(t, handler, "key-slow", "acct-8", 800), pay(t, handler, "key-slow", "acct-8", 900)
	if timeout.Stop() {
		close(gateway.release)
	}
	repeat.wantStatus(409)
	other.wantStatus(422)
	(<-first).wantStatus(201)
	pay(t, handler, "key-slow", "acct-8", 800).wantStatus(201).wantHeader("Idempotent-Replayed", "true")
}

func TestConcurrentRequestsWithOneKeyChargeExactlyOnce(t *testing.T) {
	gateway := &payments.FakeGateway{}
	handler := serve(gateway)
	var created, conflicts atomic.Int32
	var group sync.WaitGroup
	for range 10 {
		group.Go(func() {
			switch pay(t, handler, "key-race", "acct-7", 7700).Code {
			case http.StatusCreated:
				created.Add(1)
			case http.StatusConflict:
				conflicts.Add(1)
			}
		})
	}
	group.Wait()
	wantCharges(t, gateway, 1)
	if created.Load() == 0 || created.Load()+conflicts.Load() != 10 {
		t.Errorf("%d created and %d conflicts, want at least one created and 10 in all", created.Load(), conflicts.Load())
	}
	pay(t, handler, "key-race", "acct-7", 7700).wantStatus(201).wantHeader("Idempotent-Replayed", "true")
}
