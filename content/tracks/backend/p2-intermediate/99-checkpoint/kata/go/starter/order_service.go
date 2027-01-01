package outbox

// OrderService places orders and writes their events.
type OrderService struct {
	db *Database
}

func NewOrderService(db *Database) *OrderService { return &OrderService{db} }

// Place saves the order and its OrderPlaced event together, or neither.
func (s *OrderService) Place(request NewOrder) (Order, error) {
	panic("todo insert the order and its event in one transaction")
}
