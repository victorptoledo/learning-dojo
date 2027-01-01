package events

import (
	"fmt"
)

// Service places and cancels orders. Today it writes to two systems and hopes.
type Service struct {
	db     *Database
	broker Broker
}

func NewService(db *Database, broker Broker) *Service {
	return &Service{db: db, broker: broker}
}

func (s *Service) Place(orderID, customerID string, amountCents int64) error {
	return s.db.InTransaction(func(tx *Tx) error {
		if _, exists := tx.Orders[orderID]; exists {
			return fmt.Errorf("duplicate order %s", orderID)
		}
		tx.Orders[orderID] = OrderRow{OrderID: orderID, CustomerID: customerID, AmountCents: amountCents, Status: Placed}
		err := s.broker.Publish(Event{
			ID: "evt-" + orderID + "-placed", Type: OrderPlaced,
			OrderID: orderID, CustomerID: customerID, AmountCents: amountCents,
		})
		if err != nil {
			return err
		}
		if amountCents < 1 {
			return fmt.Errorf("bad amount %d", amountCents)
		}
		return nil
	})
}

func (s *Service) Cancel(orderID string) error {
	row, ok := s.db.Orders()[orderID]
	if !ok {
		return fmt.Errorf("unknown order %s", orderID)
	}
	err := s.db.InTransaction(func(tx *Tx) error {
		row.Status = Cancelled
		tx.Orders[orderID] = row
		return nil
	})
	if err != nil {
		return err
	}
	return s.broker.Publish(Event{
		ID: "evt-" + orderID + "-cancelled", Type: OrderCancelled,
		OrderID: orderID, CustomerID: row.CustomerID, AmountCents: row.AmountCents,
	})
}
