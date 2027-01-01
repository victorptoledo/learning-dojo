// Package shop is the composition root: the one place that knows every package and wires them
// together.
package shop

import (
	"dojo/shop/application"
	"dojo/shop/domain"
	"dojo/shop/infra"
)

// PlaceOrder wires the use case over a table.
func PlaceOrder(table *infra.OrderTable) *application.PlaceOrder {
	rates := infra.NewFxAPIRates(infra.FxAPIClient{})
	return application.NewPlaceOrder(table, domain.NewPriceConverter(rates))
}
