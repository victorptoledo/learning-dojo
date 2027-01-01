// Package catalog is what the catalogue module publishes.
package catalog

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
