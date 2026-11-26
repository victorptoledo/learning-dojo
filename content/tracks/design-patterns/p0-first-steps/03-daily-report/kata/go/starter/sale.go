// Package report prints the shop's daily sales report.
package report

import "time"

// Day is a calendar day written as YYYY-MM-DD.
type Day string

// DayOf is the calendar day of t, in t's own location.
func DayOf(t time.Time) Day {
	return Day(t.Format(time.DateOnly))
}

// AddDays moves d by n calendar days.
func (d Day) AddDays(n int) Day {
	t, err := time.Parse(time.DateOnly, string(d))
	if err != nil {
		panic(err)
	}
	return DayOf(t.AddDate(0, 0, n))
}

// Sale is one line of the till: a product sold on a day, for an amount in cents.
type Sale struct {
	Product string
	Day     Day
	Cents   int64
}
