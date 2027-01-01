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
	products, items := sales.NewProducts(), warehouse.NewStockItems()
	for _, old := range legacy {
		products.Save(sales.Product{
			SKU: old.SKU, Name: old.Name, PriceCents: old.PriceCents, Discontinued: old.Discontinued,
		})
		items.Save(warehouse.StockItem{
			SKU: old.SKU, WeightGrams: old.WeightGrams, Bin: old.BinLocation, OnHand: old.StockOnHand,
		})
	}
	stock := warehouse.NewService(items)
	return &Shop{Sales: sales.NewService(products, stock), Warehouse: stock}
}
