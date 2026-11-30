// Package customers answers questions about the shop's customers.
package customers

// Customer is a customer: name, ISO country code, whether the account is active and how many
// orders it placed.
type Customer struct {
	Name    string
	Country string
	Active  bool
	Orders  int
}
