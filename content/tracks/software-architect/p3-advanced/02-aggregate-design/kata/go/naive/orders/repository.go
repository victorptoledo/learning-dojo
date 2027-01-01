package orders

// Repository keeps orders in memory, keyed by the root's identity: one repository per aggregate.
type Repository struct {
	orders map[OrderID]*Order
}

func NewRepository() *Repository {
	return &Repository{orders: map[OrderID]*Order{}}
}

func (r *Repository) Save(order *Order) {
	r.orders[order.id] = order
}

func (r *Repository) Find(id OrderID) (*Order, bool) {
	order, ok := r.orders[id]
	return order, ok
}
