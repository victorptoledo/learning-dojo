package outbox

import (
	"time"
)

// OutboxRelay publishes the events of the outbox. A scheduler would call it every second.
type OutboxRelay struct {
	db     *Database
	broker MessageBroker
	now    func() time.Time
}

func NewOutboxRelay(db *Database, broker MessageBroker, now func() time.Time) *OutboxRelay {
	return &OutboxRelay{db, broker, now}
}

// PublishPending publishes the next pending events in order, and stops at the first failure.
func (r *OutboxRelay) PublishPending(batchSize int) (RelayResult, error) {
	panic("todo publish the pending events in order")
}
