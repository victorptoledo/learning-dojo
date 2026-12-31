// Package shop is the composition root: the one place that knows every implementation.
package shop

import (
	"dojo/shop/checkout"
	"dojo/shop/pricing/legacy"
	"dojo/shop/pricing/modern"
	"dojo/shop/pricing/strangler"
)

type Shop struct {
	Checkout *checkout.Checkout
	Pricing  *strangler.Pricing
}

func New() *Shop {
	routed := strangler.New(legacy.Pricing{}, modern.Pricing{})
	return &Shop{Checkout: checkout.New(routed), Pricing: routed}
}
