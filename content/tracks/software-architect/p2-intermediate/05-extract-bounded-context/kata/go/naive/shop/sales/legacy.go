package sales

import (
	"dojo/shop/catalog"
)

// ProductOf reads a product from the legacy format.
func ProductOf(old catalog.Product) Product {
	return Product{SKU: old.SKU, Name: old.Name, PriceCents: old.PriceCents, Discontinued: old.Discontinued}
}
