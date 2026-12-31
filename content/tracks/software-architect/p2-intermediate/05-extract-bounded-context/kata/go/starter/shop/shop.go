// Package shop is the composition root.
package shop

import (
	"dojo/shop/catalog"
	"dojo/shop/sales"
	"dojo/shop/warehouse"
)

// Shop is the wired shop. Do not change it.
type Shop struct {
	Sales     *sales.Service
	Warehouse *warehouse.Service
}

func New(legacy ...*catalog.Product) *Shop {
	repository := catalog.NewRepository()
	for _, product := range legacy {
		repository.Save(product)
	}
	return &Shop{Sales: sales.NewService(repository), Warehouse: warehouse.NewService(repository)}
}
