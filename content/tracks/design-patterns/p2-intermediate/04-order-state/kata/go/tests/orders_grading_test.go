package orders_test

import (
	"errors"
	"go/ast"
	"go/token"
	"reflect"
	"slices"
	"testing"

	"dojo/orders"
)

// ok fails the test on an unexpected error (the grading tests keep their own helpers).
func ok(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}

func refused(t *testing.T, message string, err error) {
	t.Helper()
	var transition *orders.TransitionError
	if !errors.As(err, &transition) || err.Error() != message {
		t.Errorf("got %v, want the TransitionError %q", err, message)
	}
}

func TestEveryIllegalTransitionIsRefusedWithTheOldMessage(t *testing.T) {
	created := orders.NewOrder("a", 100)
	refused(t, "cannot deliver an order that is created", created.Deliver())

	paid := orders.NewOrder("b", 100)
	ok(t, paid.Pay())
	refused(t, "cannot pay an order that is paid", paid.Pay())
	refused(t, "cannot deliver an order that is paid", paid.Deliver())

	shipped := orders.NewOrder("c", 100)
	ok(t, shipped.Pay())
	ok(t, shipped.Ship("T"))
	refused(t, "cannot cancel an order that is shipped", shipped.Cancel("late"))
	refused(t, "cannot pay an order that is shipped", shipped.Pay())

	delivered := orders.NewOrder("d", 100)
	ok(t, delivered.Pay())
	ok(t, delivered.Ship("T"))
	ok(t, delivered.Deliver())
	refused(t, "cannot ship an order that is delivered", delivered.Ship("T2"))
	refused(t, "cannot cancel an order that is delivered", delivered.Cancel("x"))

	cancelled := orders.NewOrder("e", 100)
	ok(t, cancelled.Cancel("dup"))
	refused(t, "cannot pay an order that is cancelled", cancelled.Pay())
	refused(t, "cannot cancel an order that is cancelled", cancelled.Cancel("again"))
}

func TestAFailedTransitionLeavesTheOrderAsItWas(t *testing.T) {
	order := orders.NewOrder("f", 500)
	ok(t, order.Pay())
	if err := order.Ship(" "); !errors.Is(err, orders.ErrNoTracking) {
		t.Errorf("a blank tracking number gave %v", err)
	}
	if err := order.Deliver(); err == nil {
		t.Errorf("a paid order cannot be delivered")
	}
	if order.State() != (orders.Paid{TotalCents: 500}) || order.Status() != "PAID" {
		t.Errorf("the order changed: %#v, %s", order.State(), order.Status())
	}
}

func TestStatesCarryOnlyTheirOwnData(t *testing.T) {
	order := orders.NewOrder("g", 4200)
	if order.State() != (orders.Created{TotalCents: 4200}) {
		t.Errorf("State() = %#v", order.State())
	}
	ok(t, order.Pay())
	ok(t, order.Ship("TRK-1"))
	ok(t, order.Deliver())
	want := []orders.OrderState{orders.Created{TotalCents: 4200}, orders.Paid{TotalCents: 4200}, orders.Shipped{Tracking: "TRK-1"}, orders.Delivered{Tracking: "TRK-1"}}
	history := order.History()
	if !slices.Equal(history, want) {
		t.Errorf("History() = %#v", history)
	}
	history[0] = nil
	if order.History()[0] == nil {
		t.Errorf("History() should return a copy")
	}
}

func TestCancellingRefundsOnlyWhatWasPaid(t *testing.T) {
	unpaid := orders.NewOrder("h", 700)
	ok(t, unpaid.Cancel("out of stock"))
	if unpaid.State() != (orders.Cancelled{Reason: "out of stock", RefundedCents: 0}) || unpaid.Describe() != "h: cancelled (out of stock), refunded 0.00" {
		t.Errorf("got %#v, %q", unpaid.State(), unpaid.Describe())
	}
	paid := orders.NewOrder("i", 705)
	ok(t, paid.Pay())
	ok(t, paid.Cancel("fraud"))
	if paid.State() != (orders.Cancelled{Reason: "fraud", RefundedCents: 705}) || paid.Describe() != "i: cancelled (fraud), refunded 7.05" {
		t.Errorf("got %#v, %q", paid.State(), paid.Describe())
	}
}

func TestTransitionsWorkOnTheStatesAlone(t *testing.T) {
	var state orders.OrderState = orders.Created{TotalCents: 300}
	var err error
	for _, step := range []func(orders.OrderState) (orders.OrderState, error){
		func(s orders.OrderState) (orders.OrderState, error) { return s.Pay() },
		func(s orders.OrderState) (orders.OrderState, error) { return s.Ship("X") },
		func(s orders.OrderState) (orders.OrderState, error) { return s.Deliver() },
	} {
		if state, err = step(state); err != nil {
			t.Fatal(err)
		}
	}
	if state != (orders.Delivered{Tracking: "X"}) || state.Name() != "delivered" {
		t.Errorf("got %#v", state)
	}
	_, err = orders.Created{TotalCents: 1}.Deliver()
	refused(t, "cannot deliver an order that is created", err)
	if next, _ := (orders.Paid{TotalCents: 1}).Cancel("r"); next != (orders.Cancelled{Reason: "r", RefundedCents: 1}) {
		t.Errorf("got %#v", next)
	}
}

func TestStructureTheStateIsAClosedFamilyOfValues(t *testing.T) {
	iface := reflect.TypeFor[orders.OrderState]()
	closed := false
	for i := range iface.NumMethod() {
		closed = closed || !iface.Method(i).IsExported()
	}
	if !closed {
		t.Errorf("OrderState should have an unexported method, so only this package's five states implement it")
	}
	var markers []string
	for _, file := range []string{"state.go"} {
		ast.Inspect(source(t, file), func(n ast.Node) bool {
			if fn, ok := n.(*ast.FuncDecl); ok && fn.Recv != nil && !fn.Name.IsExported() && len(fn.Type.Params.List) == 0 && fn.Type.Results == nil {
				markers = append(markers, exprName(fn.Recv.List[0].Type))
			}
			return true
		})
	}
	slices.Sort(markers)
	if !slices.Equal(markers, []string{"Cancelled", "Created", "Delivered", "Paid", "Shipped"}) {
		t.Errorf("state.go should give exactly the five states the marker method; it gives %v", markers)
	}
	for _, state := range []any{orders.Created{}, orders.Paid{}, orders.Shipped{}, orders.Delivered{}, orders.Cancelled{}} {
		if typ := reflect.TypeOf(state); typ.Kind() != reflect.Struct || !typ.Comparable() {
			t.Errorf("%s should be a comparable struct value", typ.Name())
		}
	}
}

func TestStructureTheOrderHoldsAStateNotAStatusString(t *testing.T) {
	typ := reflect.TypeFor[orders.Order]()
	strs, states := 0, 0
	stateType := reflect.TypeFor[orders.OrderState]()
	for i := range typ.NumField() {
		switch field := typ.Field(i).Type; {
		case field.Kind() == reflect.String:
			strs++
		case field == stateType || field.Kind() == reflect.Slice && field.Elem() == stateType:
			states++
		}
	}
	if strs != 1 || strs+states != typ.NumField() {
		t.Errorf("Order should hold its id and its states (the current one and the history), nothing else")
	}
	file := source(t, "order.go")
	compares := count(file, func(n ast.Node) bool {
		switch e := n.(type) {
		case *ast.BinaryExpr:
			lit, ok := e.Y.(*ast.BasicLit)
			return (e.Op == token.EQL || e.Op == token.NEQ) && ok && lit.Kind == token.STRING
		case *ast.SwitchStmt:
			return e.Tag != nil
		}
		return false
	})
	if compares > 0 {
		t.Errorf("Order should not compare status strings or switch on the state's name")
	}
	if count(file, func(n ast.Node) bool { _, ok := n.(*ast.TypeSwitchStmt); return ok }) == 0 {
		t.Errorf("Describe should use a type switch over the states")
	}
}
