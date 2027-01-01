package outbox

// ShippingConsumer creates one shipment per order, however often its event arrives.
type ShippingConsumer struct {
	db *Database
}

func NewShippingConsumer(db *Database) *ShippingConsumer { return &ShippingConsumer{db} }

// Handle returns true when the event was processed now, and false when there was nothing to do.
func (c *ShippingConsumer) Handle(eventID, eventType, payload string) (bool, error) {
	panic("todo insert the processed event and the shipment in one transaction")
}
