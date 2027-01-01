package checkout

import (
	"sync"
)

// Order is a row of the orders table.
type Order struct {
	ID int64
	// CustomerName is the old column: the version in production still reads it.
	CustomerName string
	// Customer is the new column: nil in the rows from before the migration.
	Customer   *string
	SKU        string
	Quantity   int
	TotalCents int64
	Status     OrderStatus
	Reason     string
}

// Orders stands for the orders table: every method is one short transaction.
type Orders struct {
	mu   sync.Mutex
	rows map[int64]Order
}

func NewOrders() *Orders { return &Orders{rows: map[int64]Order{}} }

// Add returns the id of the new order.
func (o *Orders) Add(request CheckoutRequest, customerName string, customer *string, status OrderStatus) int64 {
	o.mu.Lock()
	defer o.mu.Unlock()
	id := int64(len(o.rows) + 1)
	o.rows[id] = Order{
		ID: id, CustomerName: customerName, Customer: customer,
		SKU: request.SKU, Quantity: request.Quantity, TotalCents: request.TotalCents, Status: status,
	}
	return id
}

func (o *Orders) Find(id int64) (Order, bool) {
	o.mu.Lock()
	defer o.mu.Unlock()
	order, ok := o.rows[id]
	return order, ok
}

func (o *Orders) SetStatus(id int64, status OrderStatus, reason string) {
	o.Transaction(func(rows map[int64]Order) {
		order := rows[id]
		order.Status, order.Reason = status, reason
		rows[id] = order
	})
}

// Transaction gives the function all the rows, by id, to read and to change. Nobody else can until it
// returns.
func (o *Orders) Transaction(change func(rows map[int64]Order)) {
	o.mu.Lock()
	defer o.mu.Unlock()
	change(o.rows)
}
