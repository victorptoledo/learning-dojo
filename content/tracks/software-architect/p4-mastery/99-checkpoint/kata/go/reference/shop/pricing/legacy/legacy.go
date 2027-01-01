// Package legacy is the adapter that keeps the engine's strings out of the rest of the shop.
package legacy

import (
	"dojo/legacy/priceengine"
	"dojo/shop/pricing"
)

var codes = map[pricing.Category]string{
	pricing.Books:       "BK",
	pricing.Electronics: "EL",
	pricing.Grocery:     "GR",
}

// Pricing provides pricing.Pricer with the engine from 2009.
type Pricing struct{}

func (Pricing) PriceCents(request pricing.Request) (int64, error) {
	customer := "G"
	if request.Member {
		customer = "M"
	}
	return priceengine.Calc(codes[request.Category], request.UnitPriceCents, request.Quantity, customer)
}
