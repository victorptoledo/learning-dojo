package report

import "time"

// SaleArchive stands in for the shop's sales database. In real life this would run a
// query; here it returns a fixed list. Leave the data as it is.
type SaleArchive struct{}

// All returns every sale in the archive.
func (SaleArchive) All() []Sale {
	today := DayOf(time.Now())
	return []Sale{
		{Product: "coffee", Day: today, Cents: 350},
		{Product: "croissant", Day: today, Cents: 280},
		{Product: "coffee", Day: today, Cents: 350},
		{Product: "tea", Day: today.AddDays(-1), Cents: 300},
	}
}

// SalesOn returns only the sales of day.
func (a SaleArchive) SalesOn(day Day) []Sale {
	var sales []Sale
	for _, sale := range a.All() {
		if sale.Day == day {
			sales = append(sales, sale)
		}
	}
	return sales
}
