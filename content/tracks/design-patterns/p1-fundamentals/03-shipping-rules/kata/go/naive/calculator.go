package shipping

import (
	"errors"
	"fmt"
	"maps"
	"slices"
)

// ShippingCalculator is naive: the rules are functions now, but it still finds one by
// comparing names in a loop, a branch per method in disguise. The structure tests must
// catch it.
type ShippingCalculator struct {
	rules map[string]ShippingRule
}

// NewShippingCalculator uses any rules.
func NewShippingCalculator(rules map[string]ShippingRule) ShippingCalculator {
	return ShippingCalculator{rules: maps.Clone(rules)}
}

// DefaultCalculator is the calculator with the shop's methods.
func DefaultCalculator() ShippingCalculator {
	return NewShippingCalculator(BuiltIn())
}

// QuoteCents prices parcel for method.
func (c ShippingCalculator) QuoteCents(method string, parcel Parcel) (int64, error) {
	for name, rule := range c.rules {
		if name == method {
			return rule(parcel)
		}
	}
	return 0, fmt.Errorf("unknown shipping method: %s", method)
}

// Methods are the method names, sorted.
func (c ShippingCalculator) Methods() []string {
	return slices.Sorted(maps.Keys(c.rules))
}

// With is a new calculator that also knows method.
func (c ShippingCalculator) With(method string, rule ShippingRule) ShippingCalculator {
	more := maps.Clone(c.rules)
	more[method] = rule
	return ShippingCalculator{rules: more}
}

// Cheapest is the method with the lowest price for parcel.
func (c ShippingCalculator) Cheapest(parcel Parcel) (string, error) {
	best, found := "", false
	var bestPrice int64
	for _, method := range c.Methods() {
		price, err := c.QuoteCents(method, parcel)
		if err == nil && (!found || price < bestPrice) {
			best, bestPrice, found = method, price, true
		}
	}
	if !found {
		return "", errors.New("no method can ship this parcel")
	}
	return best, nil
}
