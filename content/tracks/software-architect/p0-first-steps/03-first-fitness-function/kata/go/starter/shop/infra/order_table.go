package infra

import (
	"fmt"
	"slices"
)

// OrderRow is the shape the order table stores. Do not change it.
type OrderRow struct {
	ID             string
	LineCount      int
	TotalEuroCents int64
}

// OrderTable is an in-memory stand-in for the orders table. Do not change it.
type OrderTable struct {
	rows []OrderRow
}

func (t *OrderTable) Insert(row OrderRow) error {
	if _, ok := t.Find(row.ID); ok {
		return fmt.Errorf("duplicate order %s", row.ID)
	}
	t.rows = append(t.rows, row)
	return nil
}

func (t *OrderTable) Find(id string) (OrderRow, bool) {
	at := slices.IndexFunc(t.rows, func(row OrderRow) bool { return row.ID == id })
	if at < 0 {
		return OrderRow{}, false
	}
	return t.rows[at], true
}

func (t *OrderTable) All() []OrderRow {
	return slices.Clone(t.rows)
}
