package outbox

import (
	"encoding/json"
	"errors"
	"fmt"
)

// ShippingConsumer creates one shipment per order, however often its event arrives.
type ShippingConsumer struct {
	db *Database
}

func NewShippingConsumer(db *Database) *ShippingConsumer { return &ShippingConsumer{db} }

// Handle returns true when the event was processed now, and false when there was nothing to do.
func (c *ShippingConsumer) Handle(eventID, eventType, payload string) (bool, error) {
	if eventType != "OrderPlaced" {
		return false, nil
	}
	var order struct {
		ID *int64 `json:"orderId"`
	}
	if err := json.Unmarshal([]byte(payload), &order); err != nil {
		return false, err
	}
	if order.ID == nil {
		return false, fmt.Errorf("no orderId in %s", payload)
	}
	err := c.db.Transaction(func(tables *Tables) error {
		if err := tables.InsertProcessed(eventID); err != nil {
			return err
		}
		tables.InsertShipment(*order.ID)
		return nil
	})
	if errors.Is(err, ErrDuplicateEvent) {
		return false, nil
	}
	return err == nil, err
}
