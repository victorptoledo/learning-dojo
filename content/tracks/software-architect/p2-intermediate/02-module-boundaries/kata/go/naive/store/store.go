// Package store is the composition root: it may know every module's private packages, nothing
// else may.
package store

import (
	"dojo/store/catalog"
	"dojo/store/catalog/lookup"
	"dojo/store/catalog/rows"
	"dojo/store/orders"
	"dojo/store/orders/placing"
	"dojo/store/shipping"
	"dojo/store/shipping/carriers"
)

// Store is the wired store, as other code sees it: three apis. Do not change it.
type Store struct {
	Catalog  catalog.Catalog
	Orders   orders.Orders
	Shipping shipping.Shipping
}

// New wires a store over these products.
func New(products ...rows.Product) *Store {
	finder, shipper := lookup.NewService(rows.NewTable(products...)), &carriers.Service{}
	return &Store{Catalog: finder, Orders: placing.NewService(finder, shipper), Shipping: shipper}
}
