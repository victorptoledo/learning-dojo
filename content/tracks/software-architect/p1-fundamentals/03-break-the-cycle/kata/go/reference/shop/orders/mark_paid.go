package orders

import (
	"fmt"
)

// MarkPaid is orders' side of billing's port: a paid invoice marks its order paid.
type MarkPaid struct {
	orders *Repository
}

func NewMarkPaid(orders *Repository) MarkPaid {
	return MarkPaid{orders: orders}
}

func (m MarkPaid) InvoicePaid(orderID string) error {
	order, ok := m.orders.Find(orderID)
	if !ok {
		return fmt.Errorf("unknown order %s", orderID)
	}
	return order.MarkPaid()
}
