package application

import (
	"dojo/shop/domain"
	"dojo/shop/infra"
)

// PlaceOrder is the use case: price an order in euros and store it.
type PlaceOrder struct {
	table     *infra.OrderTable
	converter *domain.PriceConverter
}

func NewPlaceOrder(table *infra.OrderTable, converter *domain.PriceConverter) *PlaceOrder {
	return &PlaceOrder{table: table, converter: converter}
}

// Place stores the order and returns its total in euro cents.
func (p *PlaceOrder) Place(order domain.Order) (int64, error) {
	total, err := p.converter.ToEuroCents(order.TotalCents(), order.Currency)
	if err != nil {
		return 0, err
	}
	return total, p.table.Insert(order.ToRow(total))
}
