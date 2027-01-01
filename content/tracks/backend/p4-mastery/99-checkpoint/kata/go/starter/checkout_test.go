package checkout_test

import (
	"testing"

	"dojo/checkout"
)

func TestTheFlagChoosesWhoServesTheCheckout(t *testing.T) {
	const book = `{"customerName": "Ada Lovelace", "sku": "BOOK", "quantity": 1, "totalCents": 2500, "address": "1 Main St"}`
	for percent, path := range map[int]string{0: "legacy", 100: "saga"} {
		flags := checkout.NewFlagStore()
		flags.Set(checkout.SagaCheckout, percent)
		orders := checkout.NewOrders()
		saga := checkout.NewCheckoutSaga(orders, checkout.NewSagaStore(),
			checkout.NewFakeInventory(), checkout.NewFakePayments(), checkout.NewFakeShipping())
		api := checkout.NewHandler(checkout.NewRollout(flags), saga, checkout.NewLegacyCheckout(orders), orders)
		send(t, api, "POST", "/checkout", book, "X-User", "ada").wantStatus(201).
			want("CONFIRMED", "status").want(path, "path")
	}
}
