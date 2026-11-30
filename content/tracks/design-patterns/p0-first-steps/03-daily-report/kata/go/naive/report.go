package report

import (
	"fmt"
	"sort"
	"strings"
	"time"
)

// Clock tells the current time; time.Now is one.
type Clock func() time.Time

// DailyReport is naive: the source and the clock are injected, so it is testable, but
// Render still adds up and formats by itself. The structure tests must catch it.
type DailyReport struct {
	source SaleSource
	clock  Clock
}

// NewDailyReport builds a report on the given source and clock.
func NewDailyReport(source SaleSource, clock Clock) DailyReport {
	return DailyReport{source: source, clock: clock}
}

// WithDefaults is the production wiring.
func WithDefaults() DailyReport {
	return NewDailyReport(SaleArchive{}, time.Now)
}

// Render returns the report as text.
func (r DailyReport) Render() string {
	today := DayOf(r.clock())
	totals := map[string]int64{}
	var grand int64
	for _, sale := range r.source.SalesOn(today) {
		totals[sale.Product] += sale.Cents
		grand += sale.Cents
	}
	if len(totals) == 0 {
		return "No sales on " + string(today)
	}
	products := make([]string, 0, len(totals))
	for product := range totals {
		products = append(products, product)
	}
	sort.Strings(products)
	var out strings.Builder
	out.WriteString("Sales on " + string(today) + "\n")
	for _, product := range products {
		fmt.Fprintf(&out, "%s: %d.%02d\n", product, totals[product]/100, totals[product]%100)
	}
	fmt.Fprintf(&out, "TOTAL: %d.%02d", grand/100, grand%100)
	return out.String()
}
