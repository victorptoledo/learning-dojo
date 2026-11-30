package quotes

// Quote is a priced quote: who it is for, the final amount in cents and the adjustments
// applied, in order.
type Quote struct {
	Customer    string
	Cents       int64
	Adjustments []string
}
