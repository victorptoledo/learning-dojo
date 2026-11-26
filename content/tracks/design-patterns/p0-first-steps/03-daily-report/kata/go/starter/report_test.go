// These tests describe the design you are refactoring towards, so they do not compile
// until SaleSourceFunc, TotalsOf and NewDailyReport exist (see README.md).
package report_test

import (
	"testing"
	"time"

	"dojo/report"
)

const day report.Day = "2026-03-14"

func clock() time.Time {
	return time.Date(2026, 3, 14, 10, 0, 0, 0, time.UTC)
}

func TestTotalsArePrintedPerProductInNameOrder(t *testing.T) {
	source := report.SaleSourceFunc(func(d report.Day) []report.Sale {
		return []report.Sale{{Product: "tea", Day: d, Cents: 300}, {Product: "coffee", Day: d, Cents: 350}, {Product: "coffee", Day: d, Cents: 355}}
	})
	got := report.NewDailyReport(source, clock).Render()
	want := "Sales on 2026-03-14\ncoffee: 7.05\ntea: 3.00\nTOTAL: 10.05"
	if got != want {
		t.Errorf("Render() = %q, want %q", got, want)
	}
}

func TestADayWithoutSalesSaysSo(t *testing.T) {
	none := report.SaleSourceFunc(func(report.Day) []report.Sale { return nil })
	if got := report.NewDailyReport(none, clock).Render(); got != "No sales on 2026-03-14" {
		t.Errorf("Render() = %q", got)
	}
}

func TestTheTotalsCanBeComputedWithoutAnyReport(t *testing.T) {
	totals := report.TotalsOf(day, []report.Sale{{Product: "tea", Day: day, Cents: 300}, {Product: "tea", Day: day, Cents: 250}})
	if totals.GrandTotal() != 550 {
		t.Errorf("GrandTotal() = %d, want 550", totals.GrandTotal())
	}
	want := []report.ProductTotal{{Product: "tea", Cents: 550}}
	if got := totals.ByProduct(); len(got) != 1 || got[0] != want[0] {
		t.Errorf("ByProduct() = %v, want %v", got, want)
	}
}
