package checkout

import (
	"maps"
	"slices"
)

// OrderBackfill copies CustomerName into Customer for the rows from before the migration.
type OrderBackfill struct {
	orders *Orders
}

func NewOrderBackfill(orders *Orders) *OrderBackfill { return &OrderBackfill{orders} }

// RunBatch fills up to batchSize rows, lowest ids first, and returns how many it changed.
func (b *OrderBackfill) RunBatch(batchSize int) int {
	changed := 0
	b.orders.Transaction(func(rows map[int64]Order) {
		for _, id := range slices.Sorted(maps.Keys(rows)) {
			order := rows[id]
			if order.Customer != nil {
				continue
			}
			if changed == batchSize {
				return
			}
			order.Customer = &order.CustomerName
			rows[id] = order
			changed++
		}
	})
	return changed
}

// Remaining counts the rows that still have no customer: the contract step waits for zero.
func (b *OrderBackfill) Remaining() int {
	count := 0
	b.orders.Transaction(func(rows map[int64]Order) {
		for _, order := range rows {
			if order.Customer == nil {
				count++
			}
		}
	})
	return count
}
