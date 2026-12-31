package events

import (
	"fmt"
)

// Service places and cancels orders, writing each change and its event in one transaction.
type Service struct {
	db *Database
}

func NewService(db *Database) *Service {
	return &Service{db: db}
}

func (s *Service) Place(orderID, customerID string, amountCents int64) error {
	if amountCents < 1 {
		return fmt.Errorf("bad amount %d", amountCents)
	}
	return s.db.InTransaction(func(tx *Tx) error {
		if _, exists := tx.Orders[orderID]; exists {
			return fmt.Errorf("duplicate order %s", orderID)
		}
		tx.Orders[orderID] = OrderRow{OrderID: orderID, CustomerID: customerID, AmountCents: amountCents, Status: Placed}
		tx.Outbox = append(tx.Outbox, OutboxMessage{Event: Event{
			ID: "evt-" + orderID + "-placed", Type: OrderPlaced,
			OrderID: orderID, CustomerID: customerID, AmountCents: amountCents,
		}})
		return nil
	})
}

func (s *Service) Cancel(orderID string) error {
	return s.db.InTransaction(func(tx *Tx) error {
		row, ok := tx.Orders[orderID]
		if !ok {
			return fmt.Errorf("unknown order %s", orderID)
		}
		if row.Status == Cancelled {
			return fmt.Errorf("order already cancelled %s", orderID)
		}
		row.Status = Cancelled
		tx.Orders[orderID] = row
		tx.Outbox = append(tx.Outbox, OutboxMessage{Event: Event{
			ID: "evt-" + orderID + "-cancelled", Type: OrderCancelled,
			OrderID: orderID, CustomerID: row.CustomerID, AmountCents: row.AmountCents,
		}})
		return nil
	})
}
