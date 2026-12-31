package events

import (
	"maps"
	"slices"
)

// Tx holds the working copies of the tables inside one transaction.
type Tx struct {
	Orders map[string]OrderRow
	Outbox []OutboxMessage
}

// Database is a tiny transactional database with two tables. Do not change it.
type Database struct {
	orders map[string]OrderRow
	outbox []OutboxMessage
}

func NewDatabase() *Database {
	return &Database{orders: map[string]OrderRow{}}
}

// InTransaction commits when work returns nil; an error throws every change away and is returned.
func (d *Database) InTransaction(work func(tx *Tx) error) error {
	tx := &Tx{Orders: d.Orders(), Outbox: d.Outbox()}
	if err := work(tx); err != nil {
		return err
	}
	d.orders, d.outbox = tx.Orders, tx.Outbox
	return nil
}

// Orders returns a copy of the committed orders.
func (d *Database) Orders() map[string]OrderRow {
	return maps.Clone(d.orders)
}

// Outbox returns a copy of the committed outbox, oldest first.
func (d *Database) Outbox() []OutboxMessage {
	return slices.Clone(d.outbox)
}
