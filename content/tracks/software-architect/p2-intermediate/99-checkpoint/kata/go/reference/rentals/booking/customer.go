package booking

import (
	"errors"
)

type Standing string

const (
	Good      Standing = "good"
	Suspended Standing = "suspended"
	Closed    Standing = "closed"
)

// Customer is a customer in booking's own words.
type Customer struct {
	ID, DisplayName  string
	Standing         Standing
	CreditLimitCents int64
	Business         bool
}

var ErrUnknownCustomer = errors.New("unknown customer")

// Directory is where booking finds its customers.
type Directory interface {
	// Find returns ErrUnknownCustomer when there is no such customer.
	Find(customerID string) (Customer, error)
}
