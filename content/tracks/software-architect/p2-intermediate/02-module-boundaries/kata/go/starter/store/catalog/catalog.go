// Package catalog is what the catalogue module publishes.
package catalog

import (
	"dojo/store/catalog/rows"
)

// ProductView is a product as other modules see it.
type ProductView struct {
	SKU, Name   string
	PriceCents  int64
	WeightGrams int
}

// Catalog answers questions about products.
type Catalog interface {
	Product(sku string) (ProductView, bool)
}

func ProductViewOf(row rows.Product) ProductView {
	return ProductView{SKU: row.SKU, Name: row.Title, PriceCents: row.PriceCents, WeightGrams: row.WeightGrams}
}
