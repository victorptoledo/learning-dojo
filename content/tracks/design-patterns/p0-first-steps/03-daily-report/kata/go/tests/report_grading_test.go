package report_test

import (
	"go/ast"
	"go/token"
	"reflect"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/report"
)

// The grading tests keep their own names: the visible tests may change.
const gradingDay report.Day = "2026-03-14"

var night = time.Date(2026, 3, 14, 23, 30, 0, 0, time.UTC)

func nightClock() time.Time { return night }

func sourceOf(sales ...report.Sale) report.SaleSource {
	return report.SaleSourceFunc(func(d report.Day) []report.Sale {
		out := make([]report.Sale, 0, len(sales))
		for _, sale := range sales {
			sale.Day = d
			out = append(out, sale)
		}
		return out
	})
}

func TestTheReportAsksTheSourceForTheDayOfTheClock(t *testing.T) {
	var asked []report.Day
	source := report.SaleSourceFunc(func(d report.Day) []report.Sale {
		asked = append(asked, d)
		return []report.Sale{{Product: "bagel", Day: d, Cents: 199}}
	})
	text := report.NewDailyReport(source, nightClock).Render()
	if !slices.Equal(asked, []report.Day{gradingDay}) {
		t.Errorf("the source was asked for %v, want [%s]", asked, gradingDay)
	}
	if want := "Sales on 2026-03-14\nbagel: 1.99\nTOTAL: 1.99"; text != want {
		t.Errorf("Render() = %q, want %q", text, want)
	}
}

func TestTheClockZoneDecidesTheDay(t *testing.T) {
	tokyo := func() time.Time { return night.In(time.FixedZone("JST", 9*60*60)) }
	if got := report.NewDailyReport(sourceOf(), tokyo).Render(); got != "No sales on 2026-03-15" {
		t.Errorf("Render() = %q, want the day in the clock's zone", got)
	}
}

func TestAmountsKeepTwoDecimals(t *testing.T) {
	source := sourceOf(report.Sale{Product: "a", Cents: 5}, report.Sale{Product: "b", Cents: 1000}, report.Sale{Product: "c", Cents: 12345})
	want := "Sales on 2026-03-14\na: 0.05\nb: 10.00\nc: 123.45\nTOTAL: 133.50"
	if got := report.NewDailyReport(source, nightClock).Render(); got != want {
		t.Errorf("Render() = %q, want %q", got, want)
	}
}

func TestTotalsIgnoreOtherDaysAndCannotBeChanged(t *testing.T) {
	totals := report.TotalsOf(gradingDay, []report.Sale{
		{Product: "tea", Day: gradingDay, Cents: 300},
		{Product: "tea", Day: gradingDay.AddDays(-1), Cents: 999},
		{Product: "jam", Day: gradingDay, Cents: 450},
	})
	if totals.GrandTotal() != 750 || totals.Day() != gradingDay {
		t.Errorf("GrandTotal() = %d and Day() = %s, want 750 and %s", totals.GrandTotal(), totals.Day(), gradingDay)
	}
	want := []report.ProductTotal{{Product: "jam", Cents: 450}, {Product: "tea", Cents: 300}}
	got := totals.ByProduct()
	if !slices.Equal(got, want) {
		t.Fatalf("ByProduct() = %v, want %v in name order", got, want)
	}
	got[0].Cents = 1
	if again := totals.ByProduct(); again[0].Cents != 450 {
		t.Errorf("changing the slice ByProduct returned changed the totals: ByProduct must return a copy")
	}
}

func TestStructureTheArchiveIsOneSaleSourceAmongOthers(t *testing.T) {
	if reflect.TypeFor[report.SaleSource]().Kind() != reflect.Interface {
		t.Fatalf("SaleSource must be an interface")
	}
	archive, ok := any(report.SaleArchive{}).(report.SaleSource)
	if !ok {
		t.Fatalf("SaleArchive must implement SaleSource")
	}
	today := report.DayOf(time.Now())
	sales := archive.SalesOn(today)
	if len(sales) != 3 {
		t.Errorf("SalesOn(today) returned %d sales, want 3", len(sales))
	}
	for _, sale := range sales {
		if sale.Day != today {
			t.Errorf("SalesOn(today) returned a sale of %s", sale.Day)
		}
	}
}

func TestStructureTheReportDependsOnlyOnASaleSourceAndAClock(t *testing.T) {
	file := source(t, "report.go")
	fields := structFields(t, file, "DailyReport")
	slices.Sort(fields)
	if !slices.Equal(fields, []string{"Clock", "SaleSource"}) {
		t.Errorf("DailyReport should hold a SaleSource and a Clock, nothing else; it holds %v", fields)
	}
	if contains(calls(file), "time.Now") {
		t.Errorf("report.go must read the day from the report's Clock, never call time.Now()")
	}
	archives := count(file, func(n ast.Node) bool {
		lit, ok := n.(*ast.CompositeLit)
		return ok && exprName(lit.Type) == "SaleArchive"
	})
	if archives != 1 {
		t.Errorf("only the production wiring (WithDefaults) may create a SaleArchive; found %d", archives)
	}
}

func TestStructureTheReportNeitherAddsUpNorFormats(t *testing.T) {
	file := source(t, "report.go")
	loops := count(file, func(n ast.Node) bool {
		switch s := n.(type) {
		case *ast.ForStmt, *ast.RangeStmt:
			return true
		case *ast.AssignStmt:
			return s.Tok == token.ADD_ASSIGN
		}
		return false
	})
	if loops > 0 {
		t.Errorf("report.go should delegate the arithmetic to DailyTotals: found %d loops or +=", loops)
	}
	for _, call := range calls(file) {
		if strings.HasPrefix(call, "fmt.") || strings.HasPrefix(call, "strings.") || strings.HasPrefix(call, "strconv.") {
			t.Errorf("report.go should hand the layout over to FormatReport; found %s", call)
		}
	}
	got := report.FormatReport(report.TotalsOf(gradingDay, []report.Sale{{Product: "x", Day: gradingDay, Cents: 1}}))
	if want := "Sales on 2026-03-14\nx: 0.01\nTOTAL: 0.01"; got != want {
		t.Errorf("FormatReport() = %q, want %q", got, want)
	}
	if !strings.Contains(report.WithDefaults().Render(), "coffee: 7.00") {
		t.Errorf("WithDefaults() should wire the real archive")
	}
}
