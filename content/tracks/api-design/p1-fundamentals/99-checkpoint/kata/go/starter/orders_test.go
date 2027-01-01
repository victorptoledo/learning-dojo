package orders_test

import (
	"testing"

	"dojo/orders"
)

func TestTheFirstPageHasTenOrdersByID(t *testing.T) {
	page := send(t, orders.NewHandler(orders.NewStore()), "GET", "/orders", "").wantStatus(200)
	page.want(1, "items", 0, "id").want(10, "items", 9, "id").want(nil, "items", 10)
	page.want(1, "page").want(10, "size")
}

func TestAnUnknownOrderIsA404Problem(t *testing.T) {
	send(t, orders.NewHandler(orders.NewStore()), "GET", "/orders/999999", "").
		wantStatus(404).wantHeader("Content-Type", "application/problem+json")
}
