// Package orders takes orders.
package orders

// Customer is another aggregate: customers change for their own reasons.
type Customer struct {
	ID, Name string
}
