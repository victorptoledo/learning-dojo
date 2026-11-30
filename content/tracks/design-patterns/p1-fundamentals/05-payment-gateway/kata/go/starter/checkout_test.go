// These tests describe the design you are refactoring towards, so they do not compile until
// PaymentGateway, the adapter and the decorators exist (see README.md).
package payments_test

import (
	"errors"
	"slices"
	"testing"

	"dojo/payments"
)

// scriptedClient answers with the given status codes, one per call, and records the amounts.
type scriptedClient struct {
	payments.LegacyPayClient
	statuses []int
	amounts  []string
}

func (c *scriptedClient) Submit(account, amount, currency string) int {
	c.amounts = append(c.amounts, amount)
	c.LegacyPayClient.Submit(account, amount, currency)
	if len(c.statuses) == 0 {
		return payments.StatusOK
	}
	status := c.statuses[0]
	c.statuses = c.statuses[1:]
	return status
}

func TestTheAdapterSpeaksTheSDKLanguage(t *testing.T) {
	client := &scriptedClient{}
	var gateway payments.PaymentGateway = payments.NewLegacyPayAdapter(client)
	receipt, err := gateway.Charge(payments.Payment{Account: "acc-1", Cents: 1205, Currency: "EUR"})
	if err != nil || receipt != (payments.Receipt{Reference: "LP-1", Cents: 1205}) {
		t.Errorf("Charge() = %+v, %v", receipt, err)
	}
	if !slices.Equal(client.amounts, []string{"12.05"}) {
		t.Errorf("amounts sent = %v", client.amounts)
	}
}

func TestBusyProvidersAreRetriedAndCounted(t *testing.T) {
	client := &scriptedClient{statuses: []int{payments.StatusBusy, payments.StatusOK}}
	retrying, err := payments.NewRetryingGateway(payments.NewLegacyPayAdapter(client), 3)
	if err != nil {
		t.Fatal(err)
	}
	metered := payments.NewMeteredGateway(retrying)
	checkout := payments.NewCheckoutService(metered)

	receipt, err := checkout.Pay(payments.Payment{Account: "acc-1", Cents: 500, Currency: "EUR"})
	if err != nil || receipt.Reference != "LP-2" {
		t.Errorf("Pay() = %+v, %v", receipt, err)
	}
	if metered.Successes() != 1 || metered.Failures() != 0 {
		t.Errorf("counted %d successes and %d failures", metered.Successes(), metered.Failures())
	}
}

func TestDeclinedPaymentsAreNotRetried(t *testing.T) {
	client := &scriptedClient{statuses: []int{payments.StatusDeclined, payments.StatusOK}}
	retrying, _ := payments.NewRetryingGateway(payments.NewLegacyPayAdapter(client), 3)
	checkout := payments.NewCheckoutService(retrying)
	if _, err := checkout.Pay(payments.Payment{Account: "acc-1", Cents: 500, Currency: "EUR"}); !errors.Is(err, payments.ErrDeclined) {
		t.Errorf("Pay() error = %v, want ErrDeclined", err)
	}
	if len(client.amounts) != 1 {
		t.Errorf("a decline was sent %d times", len(client.amounts))
	}
}
