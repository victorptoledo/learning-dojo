package payments

import "fmt"

// The status codes of LegacyPayClient.Submit.
const (
	StatusOK       = 0
	StatusDeclined = 1
	StatusBusy     = 2
)

// LegacyPayClient is the payment provider's SDK, version 2 from 2011. You cannot change it:
// it is a library. Amounts are strings with two decimals ("12.50"), currencies are ISO codes,
// and the result of a payment is a status code. After an accepted payment, LastReference
// gives the provider's reference.
type LegacyPayClient struct {
	counter int
	last    string
}

// Submit sends a payment and returns a status code.
func (c *LegacyPayClient) Submit(account, amount, currencyCode string) int {
	c.counter++
	c.last = fmt.Sprintf("LP-%d", c.counter)
	return StatusOK
}

// LastReference is the reference of the last payment.
func (c *LegacyPayClient) LastReference() string {
	return c.last
}
