package outbox_test

import (
	"testing"

	"dojo/outbox"
)

func TestAnOrderIsPlaced(t *testing.T) {
	handler := outbox.NewHandler(outbox.NewOrderService(outbox.NewDatabase()))
	send(t, handler, "POST", "/orders", `{"customer": "visible", "totalCents": 100}`).wantStatus(201).want(1, "id")
}
