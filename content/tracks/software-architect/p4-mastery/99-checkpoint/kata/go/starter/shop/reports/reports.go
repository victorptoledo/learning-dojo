// Package reports prices the catalogue for the monthly report. It still calls the legacy engine:
// migrating it is next quarter's work, so it stays in the fitness baseline. Do not change it.
package reports

import (
	"dojo/legacy/priceengine"
)

// GuestPriceCents is what a guest pays for a line.
func GuestPriceCents(categoryCode string, unitPriceCents int64, quantity int) (int64, error) {
	return priceengine.Calc(categoryCode, unitPriceCents, quantity, "G")
}
