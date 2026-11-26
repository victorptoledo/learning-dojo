package shipping

import (
	"errors"
	"fmt"
	"maps"
	"slices"
)

// ShippingCalculator looks up the rule for a method and applies it. New methods arrive as
// data, not as branches.
type ShippingCalculator struct {
	rules map[string]ShippingRule
}

// NewShippingCalculator uses any rules; it keeps its own copy of the map.
func NewShippingCalculator(rules map[string]ShippingRule) ShippingCalculator {
	return ShippingCalculator{rules: maps.Clone(rules)}
}

// DefaultCalculator is the calculator with the shop's methods.
func DefaultCalculator() ShippingCalculator {
	return NewShippingCalculator(BuiltIn())
}

// QuoteCents prices parcel for method, or says why it cannot.
func (c ShippingCalculator) QuoteCents(method string, parcel Parcel) (int64, error) {
	rule, ok := c.rules[method]
	if !ok {
		return 0, fmt.Errorf("unknown shipping method: %s", method)
	}
	return rule(parcel)
}

// Methods are the method names, sorted.
func (c ShippingCalculator) Methods() []string {
	return slices.Sorted(maps.Keys(c.rules))
}

// With is a new calculator that also knows method; c is unchanged.
func (c ShippingCalculator) With(method string, rule ShippingRule) ShippingCalculator {
	more := maps.Clone(c.rules)
	more[method] = rule
	return ShippingCalculator{rules: more}
}

// Cheapest is the method with the lowest price for parcel, skipping methods that refuse it;
// ties go to the name that sorts first.
func (c ShippingCalculator) Cheapest(parcel Parcel) (string, error) {
	best, found := "", false
	var bestPrice int64
	for _, method := range c.Methods() {
		price, err := c.rules[method](parcel)
		if err == nil && (!found || price < bestPrice) {
			best, bestPrice, found = method, price, true
		}
	}
	if !found {
		return "", errors.New("no method can ship this parcel")
	}
	return best, nil
}
