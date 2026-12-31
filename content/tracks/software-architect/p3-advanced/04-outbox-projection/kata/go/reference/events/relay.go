package events

import (
	"fmt"
)

// Relay moves events from the outbox to the broker, at least once and in order.
type Relay struct {
	db     *Database
	broker Broker
}

func NewRelay(db *Database, broker Broker) *Relay {
	return &Relay{db: db, broker: broker}
}

// Relay publishes the unsent messages and returns how many were published. When the broker
// fails, it stops and returns the broker's error too.
func (r *Relay) Relay() (published int, err error) {
	for position, message := range r.db.Outbox() {
		if message.Sent {
			continue
		}
		if err := r.broker.Publish(message.Event); err != nil {
			return published, fmt.Errorf("publish %s: %w", message.Event.ID, err)
		}
		err := r.db.InTransaction(func(tx *Tx) error {
			tx.Outbox[position].Sent = true
			return nil
		})
		if err != nil {
			return published, err
		}
		published++
	}
	return published, nil
}
