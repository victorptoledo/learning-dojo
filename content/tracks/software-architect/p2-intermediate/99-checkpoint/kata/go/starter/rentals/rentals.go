// Package rentals is the composition root.
package rentals

import (
	"dojo/legacy/crm"
	"dojo/rentals/billing/ledger"
	"dojo/rentals/booking"
)

func New(client *crm.Client) *booking.Service {
	return booking.NewService(client, &ledger.Ledger{})
}
