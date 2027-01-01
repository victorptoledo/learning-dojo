// Package lookup provides the catalogue's api over its own table.
package lookup

import (
	"dojo/store/catalog"
	"dojo/store/catalog/rows"
)

type Service struct {
	table *rows.Table
}

func NewService(table *rows.Table) *Service {
	return &Service{table: table}
}

func (s *Service) Product(sku string) (catalog.ProductView, bool) {
	row, ok := s.table.Find(sku)
	return catalog.ProductView{SKU: row.SKU, Name: row.Title, PriceCents: row.PriceCents, WeightGrams: row.WeightGrams}, ok
}
