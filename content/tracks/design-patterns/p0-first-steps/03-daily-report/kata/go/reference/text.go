package report

import (
	"fmt"
	"strings"
)

// FormatReport is how the totals look on paper. Changing the layout only touches this file.
func FormatReport(totals DailyTotals) string {
	products := totals.ByProduct()
	if len(products) == 0 {
		return "No sales on " + string(totals.Day())
	}
	lines := []string{"Sales on " + string(totals.Day())}
	for _, total := range products {
		lines = append(lines, total.Product+": "+money(total.Cents))
	}
	lines = append(lines, "TOTAL: "+money(totals.GrandTotal()))
	return strings.Join(lines, "\n")
}

func money(cents int64) string {
	return fmt.Sprintf("%d.%02d", cents/100, cents%100)
}
