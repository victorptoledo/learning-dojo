package events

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
	panic("todo relay the outbox")
}
