package flights_test

import (
	"fmt"
	"math"
	"math/rand"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/flights"
)

const limit = 6 * time.Second

// code is a code of this length for an index: 0 → AAAAA, 1 → AAAAB, ...
func code(index, length int) string {
	letters := make([]byte, length)
	for i := length - 1; i >= 0; i-- {
		letters[i] = byte('A' + index%26)
		index /= 26
	}
	return string(letters)
}

func codes(size, length, step int) []string {
	names := make([]string, size)
	for i := range names {
		names[i] = code(step*i, length)
	}
	return names
}

func pick(random *rand.Rand, names []string) string { return names[random.Intn(len(names))] }

// ---- slow references on small networks ----

func slowConnected(routes []route, a, b string) bool {
	region := map[string]bool{a: true}
	for range routes {
		for _, r := range routes {
			if region[r.from] || region[r.to] {
				region[r.from], region[r.to] = true, true
			}
		}
	}
	return region[b]
}

// slowWithin is the cheapest walk, by trying every walk, or -1.
func slowWithin(routes []route, at, target string, flights int) int {
	best := -1
	if at == target {
		best = 0
	}
	if flights == 0 {
		return best
	}
	for _, r := range routes {
		if r.from != at {
			continue
		}
		if rest := slowWithin(routes, r.to, target, flights-1); rest >= 0 && (best < 0 || rest+r.price < best) {
			best = rest + r.price
		}
	}
	return best
}

// slowNetwork is Prim's algorithm, looking at every route in every step.
func slowNetwork(names []string, routes []route) int {
	joined, total := map[string]bool{names[0]: true}, 0
	for len(joined) < len(names) {
		best := route{price: -1}
		for _, r := range routes {
			if joined[r.from] != joined[r.to] && (best.price < 0 || r.price < best.price) {
				best = r
			}
		}
		if best.price < 0 {
			return -1
		}
		joined[best.from], joined[best.to] = true, true
		total += best.price
	}
	return total
}

func slowSuggest(names []string, routes []route, prefix string, limit int) []string {
	degree := map[string]int{}
	for _, r := range routes {
		degree[r.from]++
		degree[r.to]++
	}
	var hits []string
	for _, name := range names {
		if strings.HasPrefix(name, prefix) {
			hits = append(hits, name)
		}
	}
	slices.Sort(hits)
	slices.SortStableFunc(hits, func(a, b string) int { return degree[b] - degree[a] })
	return hits[:min(limit, len(hits))]
}

func TestEveryAnswerMatchesSlowReferencesOnRandomNetworks(t *testing.T) {
	random := rand.New(rand.NewSource(31))
	for range 300 {
		size := 2 + random.Intn(5)
		var names []string
		net := flights.New()
		for range size {
			if name := code(random.Intn(27), 1+random.Intn(3)); !slices.Contains(names, name) {
				names = append(names, name)
				if err := net.AddAirport(name); err != nil {
					t.Fatalf("AddAirport(%q) failed: %v", name, err)
				}
			}
		}
		var routes []route
		for range random.Intn(2 * size) {
			r := route{pick(random, names), pick(random, names), random.Intn(30) * random.Intn(2)}
			if r.from == r.to {
				continue
			}
			if err := net.AddRoute(r.from, r.to, r.price); err != nil {
				t.Fatalf("AddRoute of %v failed: %v", r, err)
			}
			routes = append(routes, r)
			x, y := pick(random, names), pick(random, names)
			check(t, fmt.Sprintf("Connected %s %s after %v", x, y, routes), must(net.Connected(x, y)), slowConnected(routes, x, y))
		}
		for range 6 {
			a, b, k := pick(random, names), pick(random, names), random.Intn(4)
			check(t, fmt.Sprintf("Cheapest %s %s in %v", a, b, routes), must(net.Cheapest(a, b)), slowWithin(routes, a, b, len(names)-1))
			check(t, fmt.Sprintf("CheapestWithin %s %s %d in %v", a, b, k, routes), must(net.CheapestWithin(a, b, k)), slowWithin(routes, a, b, k))
		}
		check(t, fmt.Sprintf("NetworkCost of %v with %v", names, routes), net.NetworkCost(), slowNetwork(names, routes))
		for _, prefix := range []string{"", names[0][:1], names[0]} {
			k := random.Intn(4)
			if got, want := must(net.Suggest(prefix, k)), slowSuggest(names, routes, prefix, k); !slices.Equal(got, want) {
				t.Errorf("Suggest(%q, %d) of %v with %v = %v, want %v", prefix, k, names, routes, got, want)
			}
		}
		if t.Failed() {
			return
		}
	}
}

func TestTheFlightLimitCountsFlightsNotTheCheapestPathFoundFirst(t *testing.T) {
	net := network(t, route{"A", "B", 1}, route{"B", "C", 1}, route{"C", "D", 1}, route{"A", "C", 5})
	// The cheapest way to C has two flights; within two flights to D, C must be reached in one.
	check(t, "Cheapest A D", must(net.Cheapest("A", "D")), 3)
	for k, want := range []int{-1, -1, 6, 3} {
		check(t, fmt.Sprintf("CheapestWithin A D %d", k), must(net.CheapestWithin("A", "D", k)), want)
	}
	check(t, "CheapestWithin A A 0", must(net.CheapestWithin("A", "A", 0)), 0)
}

func TestOneRoundAddsAtMostOneFlightWhateverTheOrderOfTheRoutes(t *testing.T) {
	net := network(t, route{"A", "B", 1}, route{"B", "C", 1}, route{"C", "D", 1}, route{"D", "E", 1}, route{"A", "E", 100})
	for k, want := range map[int]int{1: 100, 2: 100, 3: 100, 4: 4, math.MaxInt: 4} {
		check(t, fmt.Sprintf("CheapestWithin A E %d", k), must(net.CheapestWithin("A", "E", k)), want)
	}
}

func TestParallelRoutesZeroPricesAndOneWayRoutes(t *testing.T) {
	net := network(t, route{"A", "B", 9}, route{"A", "B", 4}, route{"B", "C", 0}, route{"C", "A", 0})
	check(t, "Cheapest A C", must(net.Cheapest("A", "C")), 4)
	check(t, "Cheapest B A", must(net.Cheapest("B", "A")), 0)
	check(t, "Cheapest C C", must(net.Cheapest("C", "C")), 0)
	check(t, "NetworkCost", net.NetworkCost(), 0)
	check(t, "Suggest everything", must(net.Suggest("", 10)), []string{"A", "B", "C"})
	check(t, "the suggestions for Z", len(must(net.Suggest("Z", 3))), 0)
	check(t, "the suggestions with limit 0", len(must(net.Suggest("A", 0))), 0)
}

func TestNetworksOfOneAirportOrNone(t *testing.T) {
	net := flights.New()
	check(t, "NetworkCost of nothing", net.NetworkCost(), 0)
	for _, name := range []string{"SOLO", "SOLO"} {
		if err := net.AddAirport(name); err != nil {
			t.Fatalf("AddAirport failed: %v", err)
		}
	}
	check(t, "NetworkCost of one", net.NetworkCost(), 0)
	check(t, "Connected SOLO SOLO", must(net.Connected("SOLO", "SOLO")), true)
	check(t, "Cheapest SOLO SOLO", must(net.Cheapest("SOLO", "SOLO")), 0)
	check(t, "Suggest SO", must(net.Suggest("SO", 2)), []string{"SOLO"})
	if err := net.AddAirport("DUO"); err != nil {
		t.Fatalf("AddAirport failed: %v", err)
	}
	check(t, "NetworkCost of two", net.NetworkCost(), -1)
	check(t, "Connected SOLO DUO", must(net.Connected("SOLO", "DUO")), false)
}

func TestEveryBadInputIsAnError(t *testing.T) {
	net := network(t, route{"LIS", "MAD", 1})
	refused := func(what string, err error) {
		t.Helper()
		if err == nil {
			t.Errorf("%s was accepted", what)
		}
	}
	for _, bad := range []string{"", "lis", "L1S", "ABCDEFGHI", "LÍS", " LIS", "LIS\n"} {
		refused(fmt.Sprintf("AddAirport(%q)", bad), net.AddAirport(bad))
		refused(fmt.Sprintf("AddRoute from %q", bad), net.AddRoute(bad, "LIS", 1))
	}
	_, err := net.Connected("LIS", "OPO")
	refused("Connected to an unknown airport", err)
	_, err = net.Cheapest("OPO", "LIS")
	refused("Cheapest from an unknown airport", err)
	_, err = net.CheapestWithin("LIS", "OPO", 2)
	refused("CheapestWithin to an unknown airport", err)
	_, err = net.CheapestWithin("LIS", "MAD", -1)
	refused("a negative number of flights", err)
	_, err = net.Suggest("l", 3)
	refused("a prefix in lower case", err)
	_, err = net.Suggest("L", -1)
	refused("a negative limit", err)
	// a refused route leaves nothing behind
	refused("a route from OPO to itself", net.AddRoute("OPO", "OPO", 1))
	refused("a negative price", net.AddRoute("OPO", "FAO", -1))
	refused("a route to fao", net.AddRoute("OPO", "fao", 1))
	_, err = net.Cheapest("OPO", "LIS")
	refused("Cheapest after refused routes", err)
	check(t, "NetworkCost", net.NetworkCost(), 1)
}

// ---- scale ----

func TestRegionsAnswerWhileRoutesArrive(t *testing.T) {
	const size = 200_000
	random := rand.New(rand.NewSource(7))
	names := codes(size, 4, 1)
	within(t, limit, func() {
		net := flights.New()
		for _, name := range names {
			_ = net.AddAirport(name)
		}
		for i := range size {
			// a long chain first (deep trees without union by size), then random routes
			a, b := pick(random, names), pick(random, names)
			if i < size/2 {
				a, b = names[i], names[i+1]
			}
			_ = net.AddRoute(a, b, 1) // an error when a and b are the same
			must(net.Connected(pick(random, names), pick(random, names)))
		}
		check(t, "Connected at the ends of the chain", must(net.Connected(names[0], names[size/2])), true)
	})
}

func bigRoutes(seed int64, names []string, extra int) []route {
	random := rand.New(rand.NewSource(seed))
	var routes []route
	for i := range len(names) - 1 {
		routes = append(routes, route{names[i], names[i+1], 1_000}) // everything is reachable
	}
	for range extra {
		if a, b := pick(random, names), pick(random, names); a != b {
			routes = append(routes, route{a, b, 1 + random.Intn(500)})
		}
	}
	return routes
}

func TestCheapestFaresAndFlightLimitsOnALargeNetwork(t *testing.T) {
	random := rand.New(rand.NewSource(12))
	names := codes(50_000, 5, 1)
	net := network(t, bigRoutes(11, names, 300_000)...)
	within(t, limit, func() {
		for range 10 {
			a, b := pick(random, names), pick(random, names)
			best, few, more := must(net.Cheapest(a, b)), must(net.CheapestWithin(a, b, 3)), must(net.CheapestWithin(a, b, 8))
			if best < 0 || more >= 0 && more < best || few >= 0 && (more < 0 || few < more) {
				t.Errorf("%s to %s costs %d, %d within 8 flights and %d within 3", a, b, best, more, few)
			}
		}
	})
}

func TestAHugeFlightLimitOnALongChain(t *testing.T) {
	names := codes(60_000, 4, 1)
	var chain []route
	for i := range len(names) - 1 {
		chain = append(chain, route{names[i], names[i+1], 2})
	}
	within(t, limit, func() {
		net := network(t, chain...)
		for k, want := range map[int]int{math.MaxInt: 119_998, 59_999: 119_998, 59_998: -1, 50: -1} {
			check(t, fmt.Sprintf("CheapestWithin %d flights", k), must(net.CheapestWithin(names[0], names[59_999], k)), want)
		}
	})
}

func TestNetworkCostOnALargeNetwork(t *testing.T) {
	names := codes(60_000, 5, 1)
	within(t, limit, func() {
		net := network(t, bigRoutes(31, names, 300_000)...)
		first := net.NetworkCost()
		if err := net.AddRoute(names[0], names[59_999], 0); err != nil {
			t.Fatalf("AddRoute failed: %v", err)
		}
		if second := net.NetworkCost(); first <= 0 || second > first {
			t.Errorf("NetworkCost = %d, and %d with one more route", first, second)
		}
	})
}

func TestNetworkCostMatchesPrimOnAMediumNetwork(t *testing.T) {
	names := codes(500, 5, 1)
	routes := bigRoutes(41, names, 2_000)
	check(t, "NetworkCost", network(t, routes...).NetworkCost(), slowNetwork(names, routes))
}

func TestSuggestionsOnlyLookBelowThePrefix(t *testing.T) {
	random := rand.New(rand.NewSource(51))
	names := codes(140_000, 5, 3)
	within(t, limit, func() {
		net := flights.New()
		for _, name := range names {
			_ = net.AddAirport(name)
		}
		for i := range 60_000 {
			_ = net.AddRoute(names[i], names[i+1+random.Intn(80_000)], 1)
		}
		for range 30_000 {
			prefix := pick(random, names)[:3]
			found := must(net.Suggest(prefix, 5))
			if len(found) == 0 || !strings.HasPrefix(found[0], prefix) {
				t.Fatalf("Suggest(%q, 5) = %v", prefix, found)
			}
		}
	})
}
