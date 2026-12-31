package orders

// OrderLine is one line of an order.
type OrderLine struct {
	SKU            string
	Quantity       int
	UnitPriceCents int64
}

// Order is an order. Everything is exported; the rules are somewhere else.
type Order struct {
	ID         string
	Customer   Customer
	Currency   string
	Status     string
	Lines      []OrderLine
	TotalCents int64
}
