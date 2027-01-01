package outbox

import (
	"errors"
)

// Message is what goes through the broker.
type Message struct {
	EventID string
	Type    string
	Payload string
}

// MessageBroker is Kafka, RabbitMQ, SQS... Publishing can fail.
type MessageBroker interface {
	Publish(message Message) error
}

// FakeBroker remembers what it published, and fails the next FailuresLeft times.
type FakeBroker struct {
	Published    []Message
	FailuresLeft int
}

func (b *FakeBroker) Publish(message Message) error {
	if b.FailuresLeft > 0 {
		b.FailuresLeft--
		return errors.New("broker unavailable")
	}
	b.Published = append(b.Published, message)
	return nil
}
