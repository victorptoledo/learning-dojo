package payments_test

import (
	"testing"

	"dojo/payments"
)

func TestAPaymentIsCreated(t *testing.T) {
	service := payments.NewPaymentService(&payments.FakeGateway{}, payments.NewPaymentStore())
	send(t, payments.NewHandler(service), "POST", "/payments", `{"account": "acct-v", "amountCents": 100}`,
		"Idempotency-Key", "key-visible").wantStatus(201)
}
