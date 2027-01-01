package outbox

import (
	"crypto/rand"
	"maps"
	"slices"
	"sync"
)

// Tables is what a transaction reads and writes.
type Tables struct {
	orders    []Order
	events    []OutboxEvent
	shipments []int64
	processed map[string]bool
}

func (t *Tables) InsertOrder(customer string, totalCents int64) Order {
	order := Order{int64(len(t.orders) + 1), customer, totalCents}
	t.orders = append(t.orders, order)
	return order
}

func (t *Tables) InsertEvent(eventType, payload string) OutboxEvent {
	event := OutboxEvent{ID: int64(len(t.events) + 1), EventID: rand.Text(), Type: eventType, Payload: payload}
	t.events = append(t.events, event)
	return event
}

// SaveEvent replaces the event with the same id.
func (t *Tables) SaveEvent(event OutboxEvent) { t.events[event.ID-1] = event }

func (t *Tables) InsertShipment(orderID int64) { t.shipments = append(t.shipments, orderID) }

// InsertProcessed returns ErrDuplicateEvent if the event id is already there.
func (t *Tables) InsertProcessed(eventID string) error {
	if t.processed[eventID] {
		return ErrDuplicateEvent
	}
	t.processed[eventID] = true
	return nil
}

func (t *Tables) Orders() []Order { return slices.Clone(t.orders) }

// Events returns every event of the outbox, in the order they were written.
func (t *Tables) Events() []OutboxEvent { return slices.Clone(t.events) }

// Shipments returns the order id of every shipment.
func (t *Tables) Shipments() []int64 { return slices.Clone(t.shipments) }

// Database is a database in memory, with transactions. Written for you.
type Database struct {
	mu        sync.Mutex
	committed Tables
}

func NewDatabase() *Database {
	return &Database{committed: Tables{processed: map[string]bool{}}}
}

// Transaction commits what work wrote when it returns nil; otherwise it keeps nothing of it and
// returns the error. Transactions run one at a time.
func (db *Database) Transaction(work func(tables *Tables) error) error {
	db.mu.Lock()
	defer db.mu.Unlock()
	tables := Tables{
		orders:    slices.Clone(db.committed.orders),
		events:    slices.Clone(db.committed.events),
		shipments: slices.Clone(db.committed.shipments),
		processed: maps.Clone(db.committed.processed),
	}
	if err := work(&tables); err != nil {
		return err
	}
	db.committed = tables
	return nil
}
