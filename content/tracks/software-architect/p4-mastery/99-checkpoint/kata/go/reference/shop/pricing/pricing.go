// Package pricing is the port: everything the rest of the shop needs to know about pricing.
package pricing

type Category string

const (
	Books       Category = "books"
	Electronics Category = "electronics"
	Grocery     Category = "grocery"
)

// Request asks for the price of one cart line.
type Request struct {
	Category       Category
	UnitPriceCents int64
	Quantity       int
	Member         bool
}

// Pricer prices one cart line, in cents.
type Pricer interface {
	PriceCents(Request) (int64, error)
}
