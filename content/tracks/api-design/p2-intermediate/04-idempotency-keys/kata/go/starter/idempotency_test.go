package payments_test

import (
	"testing"

	"dojo/payments"
)

const visiblePayment = `{"account": "acct-1", "amountCents": 1000}`

func TestAPaymentWithAKeyIsCreated(t *testing.T) {
	api := payments.NewHandler(&payments.Gateway{}, payments.NewTicker())
	send(t, api, "POST", "/payments", visiblePayment, "X-Api-Key", "shop-1", "Idempotency-Key", "visible-1").wantStatus(201)
}

func TestAPaymentWithoutAKeyIsRefused(t *testing.T) {
	api := payments.NewHandler(&payments.Gateway{}, payments.NewTicker())
	send(t, api, "POST", "/payments", visiblePayment, "X-Api-Key", "shop-1").wantStatus(400)
}
