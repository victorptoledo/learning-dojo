package flights

// Network holds airports joined by one-way routes, each with a price.
type Network struct{}

// New returns a network without airports.
func New() *Network {
	panic("todo new")
}

// AddAirport adds an airport without routes; adding a known one does nothing.
func (n *Network) AddAirport(code string) error {
	panic("todo add airport")
}

// AddRoute adds a one-way route, and its airports when they are new.
func (n *Network) AddRoute(from, to string, price int) error {
	panic("todo add route")
}

// Connected tells whether a chain of routes, in either direction, joins the airports.
func (n *Network) Connected(a, b string) (bool, error) {
	panic("todo connected")
}

// Cheapest is the lowest total price from one airport to another, or -1.
func (n *Network) Cheapest(from, to string) (int, error) {
	panic("todo cheapest")
}

// CheapestWithin is the lowest total price with at most this number of flights, or -1.
func (n *Network) CheapestWithin(from, to string, maxFlights int) (int, error) {
	panic("todo cheapest within")
}

// Suggest returns the codes with this prefix, the most routes first, then by code.
func (n *Network) Suggest(prefix string, limit int) ([]string, error) {
	panic("todo suggest")
}

// NetworkCost is the lowest total price of routes, both ways, that join every airport, or -1.
func (n *Network) NetworkCost() int {
	panic("todo network cost")
}
