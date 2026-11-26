package payments_test

import (
	"errors"
	"go/ast"
	"slices"
	"strings"
	"testing"

	"dojo/payments"
)

var thePayment = payments.Payment{Account: "acc-9", Cents: 2599, Currency: "EUR"}

// fakeSDK is the grader's own fake SDK: scripted status codes, recorded calls.
type fakeSDK struct {
	payments.LegacyPayClient
	statuses []int
	calls    []string
}

func newFakeSDK(statuses ...int) *fakeSDK { return &fakeSDK{statuses: statuses} }

func (f *fakeSDK) Submit(account, amount, currency string) int {
	f.calls = append(f.calls, account+" "+amount+" "+currency)
	f.LegacyPayClient.Submit(account, amount, currency)
	if len(f.statuses) == 0 {
		return payments.StatusOK
	}
	status := f.statuses[0]
	f.statuses = f.statuses[1:]
	return status
}

func retrying(t *testing.T, inner payments.PaymentGateway, attempts int) payments.PaymentGateway {
	t.Helper()
	gateway, err := payments.NewRetryingGateway(inner, attempts)
	if err != nil {
		t.Fatalf("NewRetryingGateway(%d) failed: %v", attempts, err)
	}
	return gateway
}

func TestTheAdapterTranslatesAmountsAndStatusCodes(t *testing.T) {
	sdk := newFakeSDK(payments.StatusOK, payments.StatusDeclined, payments.StatusBusy, payments.StatusOK)
	adapter := payments.NewLegacyPayAdapter(sdk)
	if receipt, err := adapter.Charge(thePayment); err != nil || receipt != (payments.Receipt{Reference: "LP-1", Cents: 2599}) {
		t.Errorf("OK gave %+v, %v", receipt, err)
	}
	if _, err := adapter.Charge(thePayment); !errors.Is(err, payments.ErrDeclined) {
		t.Errorf("DECLINED gave %v, want ErrDeclined", err)
	}
	if _, err := adapter.Charge(thePayment); !errors.Is(err, payments.ErrUnavailable) {
		t.Errorf("BUSY gave %v, want ErrUnavailable", err)
	}
	if receipt, _ := adapter.Charge(payments.Payment{Account: "acc-2", Cents: 7, Currency: "USD"}); receipt != (payments.Receipt{Reference: "LP-4", Cents: 7}) {
		t.Errorf("got %+v", receipt)
	}
	_, _ = adapter.Charge(payments.Payment{Account: "acc-3", Cents: 100_000, Currency: "GBP"})
	want := []string{"acc-9 25.99 EUR", "acc-9 25.99 EUR", "acc-9 25.99 EUR", "acc-2 0.07 USD", "acc-3 1000.00 GBP"}
	if !slices.Equal(sdk.calls, want) {
		t.Errorf("SDK calls = %v, want %v", sdk.calls, want)
	}
}

func TestRetryingStopsAtTheFirstSuccessOrTheLastAttempt(t *testing.T) {
	sdk := newFakeSDK(payments.StatusBusy, payments.StatusBusy, payments.StatusOK)
	if receipt, err := retrying(t, payments.NewLegacyPayAdapter(sdk), 3).Charge(thePayment); err != nil || receipt.Reference != "LP-3" {
		t.Errorf("got %+v, %v", receipt, err)
	}
	alwaysBusy := newFakeSDK(payments.StatusBusy, payments.StatusBusy, payments.StatusBusy, payments.StatusBusy)
	if _, err := retrying(t, payments.NewLegacyPayAdapter(alwaysBusy), 2).Charge(thePayment); !errors.Is(err, payments.ErrUnavailable) {
		t.Errorf("the last attempt's error should come back, got %v", err)
	}
	if len(alwaysBusy.calls) != 2 {
		t.Errorf("tried %d times, want 2", len(alwaysBusy.calls))
	}
	never := payments.GatewayFunc(func(payments.Payment) (payments.Receipt, error) { return payments.Receipt{}, nil })
	if _, err := payments.NewRetryingGateway(never, 0); err == nil {
		t.Errorf("NewRetryingGateway(0) should fail")
	}
}

func TestRetryingNeverRepeatsADeclinedPayment(t *testing.T) {
	calls := 0
	declining := payments.GatewayFunc(func(payments.Payment) (payments.Receipt, error) {
		calls++
		return payments.Receipt{}, payments.ErrDeclined
	})
	if _, err := retrying(t, declining, 5).Charge(thePayment); !errors.Is(err, payments.ErrDeclined) {
		t.Errorf("got %v", err)
	}
	if calls != 1 {
		t.Errorf("a decline was tried %d times", calls)
	}
}

func TestDecoratorsWrapAnyGatewayAndTheirOrderMatters(t *testing.T) {
	busyTwice := func() *fakeSDK { return newFakeSDK(payments.StatusBusy, payments.StatusBusy, payments.StatusOK) }
	outside := payments.NewMeteredGateway(retrying(t, payments.NewLegacyPayAdapter(busyTwice()), 3))
	_, _ = outside.Charge(thePayment)
	if outside.Successes() != 1 || outside.Failures() != 0 {
		t.Errorf("metering outside the retries counts payments: got %d and %d", outside.Successes(), outside.Failures())
	}
	inside := payments.NewMeteredGateway(payments.NewLegacyPayAdapter(busyTwice()))
	_, _ = retrying(t, inside, 3).Charge(thePayment)
	if inside.Successes() != 1 || inside.Failures() != 2 {
		t.Errorf("metering inside the retries counts attempts: got %d and %d", inside.Successes(), inside.Failures())
	}
}

func TestTheMeteredGatewayReturnsWhatItCounts(t *testing.T) {
	boom := errors.New("boom")
	metered := payments.NewMeteredGateway(payments.GatewayFunc(func(payments.Payment) (payments.Receipt, error) {
		return payments.Receipt{}, boom
	}))
	if _, err := metered.Charge(thePayment); err != boom {
		t.Errorf("the metered gateway should return the inner error unchanged, got %v", err)
	}
	if metered.Failures() != 1 {
		t.Errorf("Failures() = %d", metered.Failures())
	}
}

func TestCheckoutValidatesAndDelegates(t *testing.T) {
	var seen []payments.Payment
	checkout := payments.NewCheckoutService(payments.GatewayFunc(func(p payments.Payment) (payments.Receipt, error) {
		seen = append(seen, p)
		return payments.Receipt{Reference: "R-1", Cents: p.Cents}, nil
	}))
	if receipt, err := checkout.Pay(thePayment); err != nil || receipt != (payments.Receipt{Reference: "R-1", Cents: 2599}) {
		t.Errorf("Pay() = %+v, %v", receipt, err)
	}
	if _, err := checkout.Pay(payments.Payment{Account: "acc", Cents: 0, Currency: "EUR"}); !errors.Is(err, payments.ErrInvalidAmount) {
		t.Errorf("a zero amount gave %v, want ErrInvalidAmount", err)
	}
	if len(seen) != 1 {
		t.Errorf("the gateway was called %d times", len(seen))
	}
}

func TestStructureOnlyTheAdapterKnowsTheSDK(t *testing.T) {
	gateway := payments.GatewayFunc(func(payments.Payment) (payments.Receipt, error) { return payments.Receipt{}, nil })
	for name, value := range map[string]any{
		"*LegacyPayAdapter": payments.NewLegacyPayAdapter(newFakeSDK()),
		"*RetryingGateway":  retrying(t, gateway, 2),
		"*MeteredGateway":   payments.NewMeteredGateway(gateway),
	} {
		if _, ok := value.(payments.PaymentGateway); !ok {
			t.Errorf("%s must implement PaymentGateway", name)
		}
	}
	checkout := source(t, "checkout.go")
	if fields := structFields(t, checkout, "CheckoutService"); !slices.Equal(fields, []string{"PaymentGateway"}) {
		t.Errorf("CheckoutService should hold only a PaymentGateway; it holds %v", fields)
	}
	for _, file := range []string{"checkout.go", "retrying.go", "metered.go"} {
		mentions := count(source(t, file), func(n ast.Node) bool {
			id, ok := n.(*ast.Ident)
			return ok && (strings.HasPrefix(id.Name, "LegacyPay") || strings.HasPrefix(id.Name, "Status"))
		})
		if mentions > 0 {
			t.Errorf("%s must not know the SDK: that is the adapter's job", file)
		}
	}
	for file, name := range map[string]string{"retrying.go": "RetryingGateway", "metered.go": "MeteredGateway"} {
		if !contains(structFields(t, source(t, file), name), "PaymentGateway") {
			t.Errorf("%s should wrap a PaymentGateway", name)
		}
	}
}
