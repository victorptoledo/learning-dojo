// Package shipping prices parcels for the shop's shipping methods.
package shipping

// Parcel is a parcel to ship: its weight in grams, the destination country code and
// whether it is fragile.
type Parcel struct {
	Grams   int
	Country string
	Fragile bool
}
