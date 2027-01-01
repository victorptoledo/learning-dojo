package payments_test

import (
	"fmt"
	"net/http"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"dojo/payments"
)

const replayed = "Idempotent-Replayed"

type shop struct {
	t       *testing.T
	gateway *payments.Gateway
	ticker  *payments.Ticker
	api     http.Handler
}

func newShop(t *testing.T) shop {
	gateway, ticker := &payments.Gateway{}, payments.NewTicker()
	return shop{t, gateway, ticker, payments.NewHandler(gateway, ticker)}
}

func (s shop) call(path, client, key, body string) answer {
	s.t.Helper()
	return send(s.t, s.api, "POST", path, body, "X-Api-Key", client, "Idempotency-Key", key)
}

func (s shop) pay(cents int) answer {
	s.t.Helper()
	return s.call("/payments", "shop-1", "key-1", fmt.Sprintf(`{"account": "acct-1", "amountCents": %d}`, cents))
}

func (s shop) wantCharges(want int64) {
	s.t.Helper()
	if got := s.gateway.Charges(); got != want {
		s.t.Errorf("%d charges, want %d", got, want)
	}
}

func (a answer) wantProblem(status int, kind string) answer {
	a.t.Helper()
	return a.wantStatus(status).
		wantHeader("Content-Type", "application/problem+json").
		want("https://api.dojo.example/problems/"+kind, "type")
}

func replies(status int) func() (payments.Reply, error) {
	return func() (payments.Reply, error) { return payments.Reply{Status: status}, nil }
}

func TestARetryWithTheSameKeyReplaysTheFirstAnswerWithoutChargingAgain(t *testing.T) {
	shop := newShop(t)
	first := shop.pay(2500).wantStatus(201).wantHeader(replayed, "").wantHeader("Location", "/payments/pay_1")
	again := shop.pay(2500).wantStatus(201).wantHeader(replayed, "true").wantHeader("Location", "/payments/pay_1")
	if first.Body.String() != again.Body.String() {
		t.Errorf("the replay is %s, want %s", again.Body, first.Body)
	}
	shop.wantCharges(1)
}

func TestTheFirstAnswerIsNotMarkedAfterItWasReplayed(t *testing.T) {
	idempotency := payments.NewIdempotency(payments.NewTicker())
	reply := payments.Reply{Status: 201, Headers: map[string]string{"Location": "/x/1"}}
	for _, want := range []string{"", "true", "true"} {
		got, err := idempotency.Execute("shop", "key", "POST /x", "body", func() (payments.Reply, error) { return reply, nil })
		if err != nil || got.Headers[replayed] != want || got.Headers["Location"] != "/x/1" {
			t.Errorf("got %v and %v, want %s: %q", got, err, replayed, want)
		}
	}
	if _, marked := reply.Headers[replayed]; marked {
		t.Error("the replay changed the headers of the first answer")
	}
}

func TestTheSameRequestWrittenDifferentlyIsStillTheSameRequest(t *testing.T) {
	shop := newShop(t)
	shop.call("/payments", "shop-1", "key-1", `{"account": "a", "amountCents": 700}`).wantStatus(201)
	shop.call("/payments", "shop-1", "key-1", "{ \"amountCents\":700,\n  \"account\":\"a\" }").
		wantStatus(201).wantHeader(replayed, "true")
	shop.wantCharges(1)
}

func TestTheSameKeyWithADifferentBodyIsA422(t *testing.T) {
	shop := newShop(t)
	shop.pay(1000).wantStatus(201)
	shop.pay(9000).wantProblem(422, "idempotency-key-reused")
	shop.wantCharges(1)
}

func TestTheSameKeyOnAnotherOperationIsA422Too(t *testing.T) {
	idempotency := payments.NewIdempotency(payments.NewTicker())
	if _, err := idempotency.Execute("shop", "key", "POST /payments", "body", replies(201)); err != nil {
		t.Fatal(err)
	}
	_, err := idempotency.Execute("shop", "key", "POST /refunds", "body", replies(201))
	if want := (payments.KeyReusedError{Key: "key"}); err != want {
		t.Errorf("the error is %v, want %v", err, want)
	}
}

func TestKeysBelongToOneClient(t *testing.T) {
	shop := newShop(t)
	body := `{"account": "acct-1", "amountCents": 1000}`
	a := shop.call("/payments", "shop-1", "key-1", body).wantStatus(201)
	b := shop.call("/payments", "shop-2", "key-1", body).wantStatus(201).wantHeader(replayed, "")
	if a.at("id") == b.at("id") {
		t.Errorf("both clients got the payment %v", a.at("id"))
	}
	shop.wantCharges(2)
}

func TestAMissingOrBlankKeyIsA400AndChargesNothing(t *testing.T) {
	shop := newShop(t)
	for _, key := range []string{"", "  "} {
		shop.call("/payments", "shop-1", key, `{"account": "a", "amountCents": 100}`).wantProblem(400, "idempotency-key-missing")
	}
	shop.wantCharges(0)
}

func TestADeclineIsAnAnswerTooAndIsReplayedWithoutASecondCharge(t *testing.T) {
	shop := newShop(t)
	shop.pay(1013).wantProblem(402, "card-declined")
	shop.pay(1013).wantProblem(402, "card-declined").wantHeader(replayed, "true")
	shop.wantCharges(1)
}

func TestAfterA503TheSameKeyMayBeRetriedAndChargesOnce(t *testing.T) {
	shop := newShop(t)
	shop.gateway.FailNextCharge()
	shop.pay(1000).wantProblem(503, "gateway-unavailable").wantHeader("Retry-After", "2")
	shop.pay(1000).wantStatus(201).wantHeader(replayed, "")
	shop.pay(1000).wantStatus(201).wantHeader(replayed, "true")
	shop.wantCharges(1)
}

func TestAnAnswerOf5xxIsNotRemembered(t *testing.T) {
	idempotency := payments.NewIdempotency(payments.NewTicker())
	for _, status := range []int{502, 201} {
		reply, err := idempotency.Execute("shop", "key", "POST /x", "body", replies(status))
		if err != nil || reply.Status != status {
			t.Errorf("status %d and %v, want %d", reply.Status, err, status)
		}
	}
}

func TestKeysAreRememberedFor24HoursAfterTheirFirstUse(t *testing.T) {
	shop := newShop(t)
	first := shop.pay(1000).wantStatus(201)
	shop.ticker.Advance(23 * time.Hour)
	shop.pay(1000).wantHeader(replayed, "true")
	shop.ticker.Advance(time.Hour)
	later := shop.pay(1000).wantStatus(201).wantHeader(replayed, "")
	if first.at("id") == later.at("id") {
		t.Error("the key still gives the old payment after 24 hours")
	}
	shop.wantCharges(2)
}

func TestRefundsAreIdempotentAsWell(t *testing.T) {
	shop := newShop(t)
	body := `{"paymentId": "pay_42", "amountCents": 500}`
	shop.call("/refunds", "shop-1", "key-1", body).wantStatus(201)
	shop.call("/refunds", "shop-1", "key-1", body).wantStatus(201).wantHeader(replayed, "true")
	if got := shop.gateway.Refunds(); got != 1 {
		t.Errorf("%d refunds, want 1", got)
	}
}

func TestTenConcurrentRequestsWithOneKeyChargeExactlyOnce(t *testing.T) {
	shop := newShop(t)
	var wait sync.WaitGroup
	var created atomic.Int64
	for range 10 {
		wait.Go(func() {
			answer := shop.pay(6100)
			switch answer.Code {
			case 201:
				created.Add(1)
			case 409:
				answer.wantHeader("Retry-After", "1")
			default:
				t.Errorf("status %d, want 201 or 409", answer.Code)
			}
		})
	}
	wait.Wait()
	if created.Load() == 0 {
		t.Error("no request got its payment")
	}
	shop.wantCharges(1)
}

func TestAKeyInProgressIsRefusedAndOtherKeysDoNotWaitForIt(t *testing.T) {
	idempotency := payments.NewIdempotency(payments.NewTicker())
	done := make(chan int, 1)
	go func() {
		reply, _ := idempotency.Execute("shop", "key", "POST /x", "body", func() (payments.Reply, error) {
			_, err := idempotency.Execute("shop", "key", "POST /x", "body", replies(201))
			if want := (payments.InProgressError{Key: "key"}); err != want {
				t.Errorf("the error is %v, want %v", err, want)
			}
			return idempotency.Execute("shop", "other", "POST /x", "body", replies(202))
		})
		done <- reply.Status
	}()
	select {
	case status := <-done:
		if status != 202 {
			t.Errorf("status %d, want 202", status)
		}
	case <-time.After(5 * time.Second):
		t.Fatal("the action runs while a lock is held")
	}
}
