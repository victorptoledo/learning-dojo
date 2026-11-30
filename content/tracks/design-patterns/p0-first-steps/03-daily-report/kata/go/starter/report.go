package report

import (
	"fmt"
	"sort"
	"strings"
	"time"
)

// DailyReport prints today's sales per product. It works, but it decides where the sales
// come from, what day it is, how to add them up and how to print them, all in one method,
// so nothing here can be tested without the real database and the real clock.
type DailyReport struct{}

// Render returns the report as text.
func (DailyReport) Render() string {
	today := DayOf(time.Now())
	totals := map[string]int64{}
	var grand int64
	for _, sale := range (SaleArchive{}).All() {
		if sale.Day == today {
			totals[sale.Product] += sale.Cents
			grand += sale.Cents
		}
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
		cents := totals[product]
		fmt.Fprintf(&out, "%s: %d.%02d\n", product, cents/100, cents%100)
	}
	fmt.Fprintf(&out, "TOTAL: %d.%02d", grand/100, grand%100)
	return out.String()
}
