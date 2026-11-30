// Package legacy is the treasury department's rate feed, written in 2009. You cannot change it.
package legacy

var quotes = map[string]string{"EURUSD": "1.0842", "GBPEUR": "1.1650", "USDJPY": "151.20"}

// FxFeed answers a pair such as "EURUSD" with "EURUSD=1.0842", or "N/A" when it has no
// quote for that pair. It only knows each pair in one direction.
type FxFeed struct{}

// Quote is the feed's answer for pair.
func (FxFeed) Quote(pair string) string {
	rate, ok := quotes[pair]
	if !ok {
		return "N/A"
	}
	return pair + "=" + rate
}
