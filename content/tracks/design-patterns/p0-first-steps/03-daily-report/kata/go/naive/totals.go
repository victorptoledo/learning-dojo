package report

import (
	"maps"
	"slices"
)

// ProductTotal is what one product sold in a day, in cents.
type ProductTotal struct {
	Product string
	Cents   int64
}

// DailyTotals is the arithmetic of the report, with no I/O: easy to test on its own.
// Its fields are unexported, so nobody changes the totals behind the report.
type DailyTotals struct {
	day       Day
	byProduct map[string]int64
}

// TotalsOf totals per product the sales made on day; sales of other days are ignored.
func TotalsOf(day Day, sales []Sale) DailyTotals {
	byProduct := map[string]int64{}
	for _, sale := range sales {
		if sale.Day == day {
			byProduct[sale.Product] += sale.Cents
		}
	}
	return DailyTotals{day: day, byProduct: byProduct}
}

// Day is the day the totals are for.
func (t DailyTotals) Day() Day { return t.day }

// ByProduct returns a fresh slice of the totals, in product name order.
func (t DailyTotals) ByProduct() []ProductTotal {
	totals := make([]ProductTotal, 0, len(t.byProduct))
	for _, product := range slices.Sorted(maps.Keys(t.byProduct)) {
		totals = append(totals, ProductTotal{Product: product, Cents: t.byProduct[product]})
	}
	return totals
}

// GrandTotal is the sum of every product.
func (t DailyTotals) GrandTotal() int64 {
	var sum int64
	for _, cents := range t.byProduct {
		sum += cents
	}
	return sum
}
