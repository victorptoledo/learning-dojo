package outbox

import (
	"encoding/json"
)

// OrderService places orders and writes their events.
type OrderService struct {
	db *Database
}

func NewOrderService(db *Database) *OrderService { return &OrderService{db} }

// Place saves the order and its OrderPlaced event together, or neither.
func (s *OrderService) Place(request NewOrder) (Order, error) {
	var order Order
	err := s.db.Transaction(func(tables *Tables) error {
		order = tables.InsertOrder(request.Customer, request.TotalCents)
		payload, err := json.Marshal(orderPlaced{order.ID, order.Customer, order.TotalCents})
		if err != nil {
			return err
		}
		tables.InsertEvent("OrderPlaced", string(payload))
		if order.Customer == "blocked" {
			return ErrOrderRefused
		}
		return nil
	})
	return order, err
}

type orderPlaced struct {
	OrderID    int64  `json:"orderId"`
	Customer   string `json:"customer"`
	TotalCents int64  `json:"totalCents"`
}
