package orders

// DomainEvent is something that happened to an order, in the past tense. The unexported
// method keeps other packages from adding events.
type DomainEvent interface {
	isDomainEvent()
}

type OrderSubmitted struct {
	OrderID    OrderID
	CustomerID CustomerID
	Total      Money
}

type OrderCancelled struct {
	OrderID OrderID
	Reason  string
}

func (OrderSubmitted) isDomainEvent() {}
func (OrderCancelled) isDomainEvent() {}
