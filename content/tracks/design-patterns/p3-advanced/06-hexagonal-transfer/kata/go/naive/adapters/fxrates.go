package adapters

import (
	"fmt"
	"math"
	"strconv"
	"strings"

	"dojo/bank/domain"
)

// Quoter is the part of the legacy feed the rates adapter uses.
type Quoter interface {
	Quote(pair string) string
}

// LegacyFxRates is the anti-corruption layer: it turns the 2009 feed's "EURUSD=1.0842"
// strings and "N/A" answers into the domain's rates and errors, and inverts pairs the feed
// knows only one way.
type LegacyFxRates struct {
	feed Quoter
}

// NewLegacyFxRates reads rates from feed.
func NewLegacyFxRates(feed Quoter) *LegacyFxRates {
	return &LegacyFxRates{feed: feed}
}

// Rate asks for from+to, then for to+from and inverts it (rounded half-even to 6 places).
func (r *LegacyFxRates) Rate(from, to string) (float64, error) {
	if direct, ok := parse(r.feed.Quote(from + to)); ok {
		return direct, nil
	}
	if inverse, ok := parse(r.feed.Quote(to + from)); ok {
		return math.RoundToEven(1/inverse*1e6) / 1e6, nil
	}
	return 0, fmt.Errorf("%w: %s to %s", domain.ErrRateUnavailable, from, to)
}

func parse(answer string) (float64, bool) {
	_, rate, found := strings.Cut(answer, "=")
	if !found {
		return 0, false
	}
	value, err := strconv.ParseFloat(rate, 64)
	return value, err == nil
}
