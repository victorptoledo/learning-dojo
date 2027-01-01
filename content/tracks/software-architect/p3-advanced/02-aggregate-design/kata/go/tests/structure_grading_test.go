package dojo_test

import (
	"reflect"
	"strings"
	"testing"

	"dojo/orders"
)

func TestStructureOrderIsAClosedRoot(t *testing.T) {
	for _, field := range reflect.VisibleFields(reflect.TypeFor[orders.Order]()) {
		if field.IsExported() {
			t.Errorf("the field %s of Order is exported", field.Name)
		}
	}
	for method := range reflect.TypeFor[*orders.Order]().Methods() {
		if strings.HasPrefix(method.Name, "Set") {
			t.Errorf("Order should have no setter, but has %s", method.Name)
		}
	}
}

func TestStructureLinesCannotBeUsedToChangeTheOrder(t *testing.T) {
	order := newOrder(t)
	addLine(t, order, "pen", 1, 100)
	order.Lines()[0].Quantity = 99
	if got := order.Lines()[0].Quantity; got != 1 {
		t.Errorf("changing the slice from Lines() changed the order: quantity %d", got)
	}
}

func TestValueObjectsValidateThemselves(t *testing.T) {
	for _, c := range []struct {
		cents    int64
		currency string
	}{{-1, "EUR"}, {1, "EURO"}, {1, "eur"}, {1, ""}} {
		if got, err := orders.NewMoney(c.cents, c.currency); err == nil {
			t.Errorf("NewMoney(%d, %q) = %v, want an error", c.cents, c.currency, got)
		}
	}
	_, err := money(t, 1, "EUR").Plus(money(t, 1, "USD"))
	wantError(t, err, "")
	for _, c := range []struct {
		id       orders.OrderID
		customer orders.CustomerID
		currency string
	}{{" ", "c-1", "EUR"}, {"o-1", "", "EUR"}, {"o-1", "c-1", "euros"}} {
		_, err := orders.NewOrder(c.id, c.customer, c.currency)
		wantError(t, err, "")
	}
}

func TestMoneyAddsAndMultiplies(t *testing.T) {
	if got, err := money(t, 3, "EUR").Plus(money(t, 4, "EUR")); err != nil || got != money(t, 7, "EUR") {
		t.Errorf("3 + 4 = %v, %v", got, err)
	}
	if got := money(t, 3, "EUR").Times(4); got.Cents() != 12 || got.Currency() != "EUR" {
		t.Errorf("3 x 4 = %v", got)
	}
}
