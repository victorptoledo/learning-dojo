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
	var result RelayResult
	err := r.db.Transaction(func(tables *Tables) error {
		for _, event := range tables.Events() {
			if !event.PublishedAt.IsZero() || event.Dead() {
				continue
			}
			if result.Published == batchSize {
				break
			}
			if err := r.broker.Publish(Message{event.EventID, event.Type, event.Payload}); err != nil {
				tables.SaveEvent(event.Failed())
				result.Failed = true
				break
			}
			tables.SaveEvent(event.Published(r.now()))
			result.Published++
		}
		return nil
	})
	return result, err
}
