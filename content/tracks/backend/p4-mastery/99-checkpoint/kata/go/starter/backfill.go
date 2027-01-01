package checkout

// OrderBackfill copies CustomerName into Customer for the rows from before the migration.
type OrderBackfill struct {
	orders *Orders
}

func NewOrderBackfill(orders *Orders) *OrderBackfill { return &OrderBackfill{orders} }

// RunBatch fills up to batchSize rows, lowest ids first, and returns how many it changed.
func (b *OrderBackfill) RunBatch(batchSize int) int {
	panic("todo copy the old column into the new one")
}

// Remaining counts the rows that still have no customer: the contract step waits for zero.
func (b *OrderBackfill) Remaining() int {
	panic("todo count the rows without a customer")
}
