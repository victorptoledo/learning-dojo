package customers_test

import (
	"go/ast"
	"os"
	"slices"
	"strings"
	"testing"

	c "dojo/customers"
)

var (
	gAna = c.Customer{Name: "ana", Country: "PT", Active: true, Orders: 12}
	gBo  = c.Customer{Name: "bo", Country: "PT", Active: true}
	gCy  = c.Customer{Name: "cy", Country: "ES", Active: true, Orders: 3}
	gDee = c.Customer{Name: "dee", Country: "PT", Orders: 40}
	gEva = c.Customer{Name: "eva", Country: "FR"}
	all  = []c.Customer{gAna, gBo, gCy, gDee, gEva}
)

func same(t *testing.T, label string, got, want []c.Customer) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("%s = %v, want %v", label, got, want)
	}
}

func sqlIs(t *testing.T, spec c.CustomerSpec, clause string, params ...any) {
	t.Helper()
	got := c.Where(spec)
	if got.Clause != clause || !slices.Equal(got.Params, params) {
		t.Errorf("Where = %q %v, want %q %v", got.Clause, got.Params, clause, params)
	}
}

func TestTheOldFindersAnswerAsBefore(t *testing.T) {
	r := c.NewCustomerRepository(all)
	same(t, "FindActive", r.FindActive(), []c.Customer{gAna, gBo, gCy})
	same(t, "FindActiveInCountry", r.FindActiveInCountry("ES"), []c.Customer{gCy})
	same(t, "FindLoyalInCountry", r.FindLoyalInCountry("PT", 1), []c.Customer{gAna})
	same(t, "FindDormant", r.FindDormant(), []c.Customer{gBo, gDee, gEva})
	if r.CountActiveOutside("PT") != 1 || r.CountActiveOutside("IT") != 3 {
		t.Errorf("CountActiveOutside = %d, %d", r.CountActiveOutside("PT"), r.CountActiveOutside("IT"))
	}
}

func TestSpecsCombineWithoutNewFinders(t *testing.T) {
	r := c.NewCustomerRepository(all)
	same(t, "MinOrders 3", r.FindAll(c.MinOrders{Count: 3}), []c.Customer{gAna, gCy, gDee})
	same(t, "not active", r.FindAll(c.Not{Spec: c.IsActive{}}), []c.Customer{gDee, gEva})
	same(t, "ES or 10 orders", r.FindAll(c.Or{Left: c.InCountry{Country: "ES"}, Right: c.MinOrders{Count: 10}}), []c.Customer{gAna, gCy, gDee})
	if got := r.Count(c.And{Left: c.InCountry{Country: "PT"}, Right: c.MinOrders{Count: 10}}); got != 2 {
		t.Errorf("Count = %d", got)
	}
	same(t, "a contradiction", r.FindAll(c.And{Left: c.IsActive{}, Right: c.Not{Spec: c.IsActive{}}}), nil)
}

func TestSpecsArePlainComparableValues(t *testing.T) {
	var a c.CustomerSpec = c.And{Left: c.IsActive{}, Right: c.InCountry{Country: "PT"}}
	if a != (c.And{Left: c.IsActive{}, Right: c.InCountry{Country: "PT"}}) {
		t.Errorf("equal specs should compare equal")
	}
	if !c.Satisfies(c.Not{Spec: c.InCountry{Country: "FR"}}, gAna) {
		t.Errorf("ana is not in FR")
	}
}

func TestSQLUsesPlaceholdersAndKeepsParameterOrder(t *testing.T) {
	sqlIs(t, c.IsActive{}, "active = TRUE")
	sqlIs(t, c.And{Left: c.IsActive{}, Right: c.InCountry{Country: "PT"}}, "(active = TRUE AND country = ?)", "PT")
	sqlIs(t, c.And{Left: c.And{Left: c.IsActive{}, Right: c.InCountry{Country: "PT"}}, Right: c.MinOrders{Count: 10}},
		"((active = TRUE AND country = ?) AND orders >= ?)", "PT", 10)
	sqlIs(t, c.Or{Left: c.Not{Spec: c.IsActive{}}, Right: c.Not{Spec: c.MinOrders{Count: 1}}}, "(NOT (active = TRUE) OR NOT (orders >= ?))", 1)
	sqlIs(t, c.Not{Spec: c.Or{Left: c.InCountry{Country: "ES"}, Right: c.MinOrders{Count: 5}}}, "NOT (country = ? OR orders >= ?)", "ES", 5)
}

func TestHostileValuesStayOutOfTheSQLText(t *testing.T) {
	evil := "x' OR '1'='1"
	sqlIs(t, c.InCountry{Country: evil}, "country = ?", evil)
}

func TestStructureTheSpecIsAClosedFamilyOfValues(t *testing.T) {
	var markers []string
	ast.Inspect(source(t, "spec.go"), func(n ast.Node) bool {
		if fn, ok := n.(*ast.FuncDecl); ok && fn.Recv != nil && !fn.Name.IsExported() && fn.Type.Results == nil && len(fn.Type.Params.List) == 0 {
			markers = append(markers, exprName(fn.Recv.List[0].Type))
		}
		return true
	})
	slices.Sort(markers)
	if !slices.Equal(markers, []string{"And", "InCountry", "IsActive", "MinOrders", "Not", "Or"}) {
		t.Errorf("spec.go should give exactly the six specs the unexported marker method; it gives %v", markers)
	}
}

func TestStructureConditionsLiveOnlyInTheSpecs(t *testing.T) {
	bad := count(source(t, "repository.go"), func(n ast.Node) bool {
		switch e := n.(type) {
		case *ast.ForStmt, *ast.RangeStmt, *ast.IfStmt:
			return true
		case *ast.SelectorExpr:
			return e.Sel.Name == "Active" || e.Sel.Name == "Country" || e.Sel.Name == "Orders"
		}
		return false
	})
	if bad > 0 {
		t.Errorf("CustomerRepository should express every finder as a spec; found %d loops, ifs or field reads", bad)
	}
	for _, file := range []string{"spec.go", "queries.go"} {
		tree := source(t, file)
		switches := count(tree, func(n ast.Node) bool { _, ok := n.(*ast.TypeSwitchStmt); return ok })
		assertions := count(tree, func(n ast.Node) bool { e, ok := n.(*ast.TypeAssertExpr); return ok && e.Type != nil })
		if switches == 0 || assertions > 0 {
			t.Errorf("%s: interpret the spec with a type switch, not with type assertions", file)
		}
	}
	text, _ := os.ReadFile("queries.go")
	if strings.Contains(string(text), "'") {
		t.Errorf("values must never be quoted into the SQL text")
	}
}
