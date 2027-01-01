package flights

import (
	"cmp"
	"container/heap"
	"fmt"
	"maps"
	"slices"
	"strings"
)

// Network holds airports joined by one-way routes, each with a price.
type Network struct {
	airports map[string]*airport
	routes   []route
	regions  unionFind
	byPrefix map[string][]*airport // a flat trie
}

type airport struct {
	id       int
	code     string
	degree   int // the number of routes, in or out
	outgoing []route
}

type route struct {
	from, to *airport
	price    int
}

// New returns a network without airports.
func New() *Network {
	return &Network{airports: map[string]*airport{}, byPrefix: map[string][]*airport{}}
}

// AddAirport adds an airport without routes; adding a known one does nothing.
func (n *Network) AddAirport(code string) error {
	if err := checkCode(code); err != nil {
		return err
	}
	n.getOrAdd(code)
	return nil
}

// AddRoute adds a one-way route, and its airports when they are new.
func (n *Network) AddRoute(from, to string, price int) error {
	if err := cmp.Or(checkCode(from), checkCode(to)); err != nil {
		return err
	}
	if from == to {
		return fmt.Errorf("a route joins two different airports, not %s twice", from)
	}
	if price < 0 {
		return fmt.Errorf("negative price %d", price)
	}
	a, b := n.getOrAdd(from), n.getOrAdd(to)
	r := route{a, b, price}
	n.routes = append(n.routes, r)
	a.outgoing = append(a.outgoing, r)
	a.degree++
	b.degree++
	n.regions.union(a.id, b.id)
	return nil
}

// Connected tells whether a chain of routes, in either direction, joins the airports.
func (n *Network) Connected(a, b string) (bool, error) {
	first, second, err := n.both(a, b)
	if err != nil {
		return false, err
	}
	return n.regions.find(first.id) == n.regions.find(second.id), nil
}

// Cheapest is the lowest total price from one airport to another, or -1.
func (n *Network) Cheapest(from, to string) (int, error) {
	source, target, err := n.both(from, to)
	if err != nil {
		return 0, err
	}
	best := map[*airport]int{source: 0}
	queue := &fareHeap{{source, 0}}
	for queue.Len() > 0 {
		cheapest := heap.Pop(queue).(fare)
		if cheapest.airport == target {
			return cheapest.price, nil
		}
		if cheapest.price > best[cheapest.airport] {
			continue // an outdated entry
		}
		for _, r := range cheapest.airport.outgoing {
			candidate := cheapest.price + r.price
			if known, ok := best[r.to]; !ok || candidate < known {
				best[r.to] = candidate
				heap.Push(queue, fare{r.to, candidate})
			}
		}
	}
	return -1, nil
}

// CheapestWithin is the lowest total price with at most this number of flights, or -1.
func (n *Network) CheapestWithin(from, to string, maxFlights int) (int, error) {
	source, target, err := n.both(from, to)
	if err != nil {
		return 0, err
	}
	if maxFlights < 0 {
		return 0, fmt.Errorf("negative flight limit %d", maxFlights)
	}
	best := map[*airport]int{source: 0}
	latest := maps.Clone(best) // what the last round made cheaper
	for flight := 0; flight < maxFlights && len(latest) > 0; flight++ {
		improved := map[*airport]int{} // apart: each round adds one flight only
		for a, soFar := range latest {
			for _, r := range a.outgoing {
				known, ok := improved[r.to]
				if !ok {
					known, ok = best[r.to]
				}
				if !ok || soFar+r.price < known {
					improved[r.to] = soFar + r.price
				}
			}
		}
		maps.Copy(best, improved)
		latest = improved
	}
	if price, ok := best[target]; ok {
		return price, nil
	}
	return -1, nil
}

// Suggest returns the codes with this prefix, the most routes first, then by code.
func (n *Network) Suggest(prefix string, limit int) ([]string, error) {
	if prefix != "" {
		if err := checkCode(prefix); err != nil {
			return nil, err
		}
	}
	if limit < 0 {
		return nil, fmt.Errorf("negative limit %d", limit)
	}
	ranked := slices.SortedFunc(slices.Values(n.byPrefix[prefix]), func(a, b *airport) int {
		return cmp.Or(cmp.Compare(b.degree, a.degree), cmp.Compare(a.code, b.code))
	})
	var codes []string
	for _, a := range ranked[:min(limit, len(ranked))] {
		codes = append(codes, a.code)
	}
	return codes, nil
}

// NetworkCost is the lowest total price of routes, both ways, that join every airport, or -1.
func (n *Network) NetworkCost() int {
	if n.regions.sets > 1 {
		return -1
	}
	var joined unionFind
	for range n.airports {
		joined.add()
	}
	total := 0
	byPrice := func(a, b route) int { return cmp.Compare(a.price, b.price) }
	for _, r := range slices.SortedFunc(slices.Values(n.routes), byPrice) {
		if joined.union(r.from.id, r.to.id) {
			total += r.price
		}
	}
	return total
}

func checkCode(code string) error {
	letters := strings.Trim(code, "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
	if letters != "" || len(code) < 1 || len(code) > 8 {
		return fmt.Errorf("not an airport code: %q", code)
	}
	return nil
}

func (n *Network) both(a, b string) (first, second *airport, err error) {
	first, second = n.airports[a], n.airports[b]
	if first == nil || second == nil {
		return nil, nil, fmt.Errorf("unknown airport in %q and %q", a, b)
	}
	return first, second, nil
}

func (n *Network) getOrAdd(code string) *airport {
	if a, known := n.airports[code]; known {
		return a
	}
	a := &airport{id: len(n.airports), code: code}
	n.airports[code] = a
	n.regions.add()
	for end := range len(code) + 1 {
		n.byPrefix[code[:end]] = append(n.byPrefix[code[:end]], a)
	}
	return a
}

type fare struct {
	airport *airport
	price   int
}

// fareHeap is a heap.Interface with the lowest price first.
type fareHeap []fare

func (h fareHeap) Len() int           { return len(h) }
func (h fareHeap) Less(i, j int) bool { return h[i].price < h[j].price }
func (h fareHeap) Swap(i, j int)      { h[i], h[j] = h[j], h[i] }
func (h *fareHeap) Push(f any)        { *h = append(*h, f.(fare)) }

func (h *fareHeap) Pop() any {
	last := (*h)[len(*h)-1]
	*h = (*h)[:len(*h)-1]
	return last
}
