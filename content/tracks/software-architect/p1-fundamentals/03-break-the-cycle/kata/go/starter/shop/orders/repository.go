package orders

// Repository is an in-memory store of orders.
type Repository struct {
	orders map[string]*Order
}

func NewRepository() *Repository {
	return &Repository{orders: map[string]*Order{}}
}

func (r *Repository) Save(order *Order) {
	r.orders[order.ID] = order
}

func (r *Repository) Find(id string) (*Order, bool) {
	order, ok := r.orders[id]
	return order, ok
}
