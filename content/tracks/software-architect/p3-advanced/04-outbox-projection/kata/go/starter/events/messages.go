// Package events places orders and tells the rest of the system about them.
package events

// The rows and events of the kata. Do not change them.

type OrderStatus string

const (
	Placed    OrderStatus = "placed"
	Cancelled OrderStatus = "cancelled"
)

type OrderRow struct {
	OrderID, CustomerID string
	AmountCents         int64
	Status              OrderStatus
}

type EventType string

const (
	OrderPlaced    EventType = "OrderPlaced"
	OrderCancelled EventType = "OrderCancelled"
)

// Event is an integration event. The ID is unique per event.
type Event struct {
	ID                  string
	Type                EventType
	OrderID, CustomerID string
	AmountCents         int64
}

// OutboxMessage is a row of the outbox table.
type OutboxMessage struct {
	Event Event
	Sent  bool
}

// Broker is a message broker. Publish returns an error when it is down.
type Broker interface {
	Publish(Event) error
}

// CustomerSummary is one row of the read model.
type CustomerSummary struct {
	CustomerID      string
	OpenOrders      int
	OpenAmountCents int64
}
