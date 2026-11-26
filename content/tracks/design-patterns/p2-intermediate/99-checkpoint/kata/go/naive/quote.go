package quotes

import "slices"

// Quote is a priced quote: who it is for, the final amount in cents and the adjustments
// applied, in order.
type Quote struct {
	Customer    string
	Cents       int64
	Adjustments []string
}

// Adjusted is a copy with a new amount and one more adjustment; q is unchanged.
func (q Quote) Adjusted(newCents int64, adjustment string) Quote {
	q.Cents = newCents
	q.Adjustments = append(slices.Clip(q.Adjustments), adjustment)
	return q
}
