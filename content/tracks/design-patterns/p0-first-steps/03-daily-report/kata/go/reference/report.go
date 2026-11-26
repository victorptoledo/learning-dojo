package report

import "time"

// Clock tells the current time; time.Now is one.
type Clock func() time.Time

// DailyReport wires the pieces: it asks the source for today's sales, totals them and
// formats them.
type DailyReport struct {
	source SaleSource
	clock  Clock
}

// NewDailyReport builds a report on the given source and clock.
func NewDailyReport(source SaleSource, clock Clock) DailyReport {
	return DailyReport{source: source, clock: clock}
}

// WithDefaults is the production wiring: the real archive and the system clock.
func WithDefaults() DailyReport {
	return NewDailyReport(SaleArchive{}, time.Now)
}

// Render returns the report as text.
func (r DailyReport) Render() string {
	today := DayOf(r.clock())
	return FormatReport(TotalsOf(today, r.source.SalesOn(today)))
}
