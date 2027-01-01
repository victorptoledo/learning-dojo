package infra

import (
	"fmt"
)

var quotes = map[string]int64{"USDEUR": 920_000, "GBPEUR": 1_170_000, "BRLEUR": 170_000}

// FxAPIClient stands in for a currency HTTP API: in production it needs a network and a key.
// Do not change it.
type FxAPIClient struct{}

// Quote is the price of one unit of the first currency, in millionths of the second, for a pair
// such as "USDEUR".
func (FxAPIClient) Quote(pair string) (int64, error) {
	rate, ok := quotes[pair]
	if !ok {
		return 0, fmt.Errorf("no quote for %s", pair)
	}
	return rate, nil
}
