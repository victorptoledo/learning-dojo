package booking

import (
	"dojo/legacy/crm"
)

// IsKnown says whether the CRM has heard of the customer.
func IsKnown(client *crm.Client, customerID string) bool {
	_, ok := client.FetchCustomer(customerID)
	return ok
}
