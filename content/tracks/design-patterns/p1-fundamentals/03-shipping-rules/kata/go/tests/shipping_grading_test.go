package shipping_test

import (
	"go/ast"
	"go/token"
	"math"
	"reflect"
	"slices"
	"testing"

	"dojo/shipping"
)

var (
	lightPT = shipping.Parcel{Grams: 1500, Country: "PT"}
	heavyES = shipping.Parcel{Grams: 3200, Country: "ES", Fragile: true}
	bulk    = shipping.Parcel{Grams: 45_000, Country: "DE"}
)

func mustQuote(t *testing.T, calculator shipping.ShippingCalculator, method string, parcel shipping.Parcel) int64 {
	t.Helper()
	price, err := calculator.QuoteCents(method, parcel)
	if err != nil {
		t.Fatalf("QuoteCents(%q) failed: %v", method, err)
	}
	return price
}

func mustRule(t *testing.T, rule shipping.ShippingRule, parcel shipping.Parcel) int64 {
	t.Helper()
	price, err := rule(parcel)
	if err != nil {
		t.Fatalf("the rule refused %+v: %v", parcel, err)
	}
	return price
}

func TestPricesDoNotChange(t *testing.T) {
	c := shipping.DefaultCalculator()
	for _, tc := range []struct {
		method string
		parcel shipping.Parcel
		want   int64
	}{
		{"standard", lightPT, 499},
		{"standard", heavyES, 499 + 300 + 700 + 300},
		{"standard", shipping.Parcel{Grams: 2000, Country: "PT"}, 499},
		{"standard", shipping.Parcel{Grams: 2001, Country: "PT"}, 499 + 150},
		{"express", heavyES, (1299+4*250)*2 + 300},
		{"pickup", lightPT, 199},
		{"freight", bulk, 4500 + 45*80},
	} {
		if got := mustQuote(t, c, tc.method, tc.parcel); got != tc.want {
			t.Errorf("%s %+v = %d, want %d", tc.method, tc.parcel, got, tc.want)
		}
	}
	if _, err := c.QuoteCents("pickup", heavyES); err == nil {
		t.Errorf("pickup should refuse a parcel abroad")
	}
	if _, err := c.QuoteCents("freight", lightPT); err == nil {
		t.Errorf("freight should refuse a light parcel")
	}
	if _, err := c.QuoteCents("", lightPT); err == nil || err.Error() != "unknown shipping method: " {
		t.Errorf("an empty method should be unknown, got %v", err)
	}
}

func TestEveryBuiltInRuleWorksOnItsOwn(t *testing.T) {
	if got := mustRule(t, shipping.Standard, shipping.Parcel{Grams: 500, Country: "FR"}); got != 499+700 {
		t.Errorf("Standard = %d", got)
	}
	if got := mustRule(t, shipping.Express, shipping.Parcel{Grams: 1000, Country: "PT"}); got != 1299+250 {
		t.Errorf("Express = %d", got)
	}
	if got := mustRule(t, shipping.Pickup, lightPT); got != 199 {
		t.Errorf("Pickup = %d", got)
	}
	if got := mustRule(t, shipping.Freight, shipping.Parcel{Grams: 30_000, Country: "PT"}); got != 4500+30*80 {
		t.Errorf("Freight = %d", got)
	}
	names := slices.Sorted(func(yield func(string) bool) {
		for name := range shipping.BuiltIn() {
			if !yield(name) {
				return
			}
		}
	})
	if !slices.Equal(names, []string{"express", "freight", "pickup", "standard"}) {
		t.Errorf("BuiltIn() names = %v", names)
	}
}

func TestStructureAShippingRuleIsAFunctionOfAParcel(t *testing.T) {
	rule := reflect.TypeFor[shipping.ShippingRule]()
	if rule.Kind() != reflect.Func || rule.NumIn() != 1 || rule.In(0) != reflect.TypeFor[shipping.Parcel]() || rule.NumOut() != 2 {
		t.Errorf("ShippingRule should be `func(Parcel) (int64, error)`, it is %v", rule)
	}
}

func TestANewMethodIsAddedWithoutTouchingTheCalculator(t *testing.T) {
	drone := func(p shipping.Parcel) (int64, error) {
		if p.Grams <= 2000 {
			return 999, nil
		}
		return math.MaxInt64, nil
	}
	c := shipping.NewShippingCalculator(map[string]shipping.ShippingRule{"drone": drone, "standard": shipping.Standard})
	if got := mustQuote(t, c, "drone", lightPT); got != 999 {
		t.Errorf("drone = %d", got)
	}
	if got := c.Methods(); !slices.Equal(got, []string{"drone", "standard"}) {
		t.Errorf("Methods() = %v", got)
	}
	if _, err := c.QuoteCents("express", lightPT); err == nil {
		t.Errorf("express is not one of this calculator's methods")
	}
}

func TestTheCalculatorKeepsItsOwnCopyOfTheRules(t *testing.T) {
	rules := map[string]shipping.ShippingRule{"standard": shipping.Standard}
	c := shipping.NewShippingCalculator(rules)
	rules["bike"] = func(shipping.Parcel) (int64, error) { return 350, nil }
	if got := c.Methods(); !slices.Equal(got, []string{"standard"}) {
		t.Errorf("changing the map after NewShippingCalculator changed the calculator: %v", got)
	}
}

func TestWithReturnsANewCalculatorAndLeavesTheOldOneAlone(t *testing.T) {
	base := shipping.DefaultCalculator()
	more := base.With("bike", func(shipping.Parcel) (int64, error) { return 350, nil })
	if got := mustQuote(t, more, "bike", lightPT); got != 350 {
		t.Errorf("bike = %d", got)
	}
	if got := more.Methods(); !slices.Equal(got, []string{"bike", "express", "freight", "pickup", "standard"}) {
		t.Errorf("Methods() = %v", got)
	}
	if slices.Contains(base.Methods(), "bike") {
		t.Errorf("With changed the original calculator")
	}
}

func TestCheapestSkipsMethodsThatRefuseTheParcel(t *testing.T) {
	c := shipping.DefaultCalculator()
	for _, tc := range []struct {
		parcel shipping.Parcel
		want   string
	}{{lightPT, "pickup"}, {heavyES, "standard"}, {bulk, "standard"}} {
		if got, err := c.Cheapest(tc.parcel); err != nil || got != tc.want {
			t.Errorf("Cheapest(%+v) = %q, %v; want %q", tc.parcel, got, err, tc.want)
		}
	}
	picky := shipping.NewShippingCalculator(map[string]shipping.ShippingRule{"pickup": shipping.Pickup})
	if _, err := picky.Cheapest(heavyES); err == nil {
		t.Errorf("no method can ship the parcel: Cheapest should fail")
	}
	flat := func(shipping.Parcel) (int64, error) { return 100, nil }
	tie := shipping.NewShippingCalculator(map[string]shipping.ShippingRule{"b": flat, "a": flat})
	if got, _ := tie.Cheapest(lightPT); got != "a" {
		t.Errorf("ties go to the method name that sorts first, got %q", got)
	}
}

func TestStructureTheCalculatorHasNoBranchPerMethod(t *testing.T) {
	file := source(t, "calculator.go")
	branches := count(file, func(n ast.Node) bool {
		switch e := n.(type) {
		case *ast.SwitchStmt:
			return true
		case *ast.BinaryExpr:
			if e.Op != token.EQL && e.Op != token.NEQ {
				return false
			}
			for _, side := range []ast.Expr{e.X, e.Y} {
				if lit, ok := side.(*ast.BasicLit); ok && lit.Kind == token.STRING {
					return true
				}
				if id, ok := side.(*ast.Ident); ok && (id.Name == "method" || id.Name == "name") {
					return true
				}
			}
		}
		return false
	})
	if branches > 0 {
		t.Errorf("ShippingCalculator should look rules up in its map, not compare method names (%d comparisons or switches)", branches)
	}
	fields := structFields(t, file, "ShippingCalculator")
	if len(fields) != 1 {
		t.Errorf("ShippingCalculator should hold only its map of rules; it holds %v", fields)
	}
	if typ := reflect.TypeFor[shipping.ShippingCalculator](); typ.NumField() != 1 || typ.Field(0).Type.Kind() != reflect.Map {
		t.Errorf("ShippingCalculator's one field should be a map of rules")
	}
}
