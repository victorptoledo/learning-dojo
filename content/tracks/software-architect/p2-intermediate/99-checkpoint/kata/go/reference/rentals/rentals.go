// Package rentals is the composition root.
package rentals

import (
	"dojo/legacy/crm"
	"dojo/rentals/billing"
	"dojo/rentals/billing/charging"
	"dojo/rentals/booking"
	"dojo/rentals/booking/acl"
)

// Rentals is the wired rental.
type Rentals struct {
	Booking *booking.Service
	Billing billing.Billing
}

func New(client *crm.Client) *Rentals {
	charges := charging.NewService()
	return &Rentals{Booking: booking.NewService(acl.NewDirectory(client), charges), Billing: charges}
}
