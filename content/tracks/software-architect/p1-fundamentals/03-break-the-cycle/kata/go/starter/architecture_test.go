package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func TestStructureBillingDoesNotUseOrders(t *testing.T) {
	components := fitness.Components(fitness.Scan("dojo/shop"), "dojo/shop")
	t.Log(components)
	if slices.Contains(components["dojo/shop/billing"], "dojo/shop/orders") {
		t.Error("billing still uses orders")
	}
}
