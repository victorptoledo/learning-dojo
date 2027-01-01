package flights_test

import (
	"fmt"
	"reflect"
	"testing"

	"dojo/flights"
)

// must turns (answer, error) into the answer, and panics on an error.
func must[T any](answer T, err error) T {
	if err != nil {
		panic(fmt.Sprintf("unexpected error: %v", err))
	}
	return answer
}

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

type route struct {
	from, to string
	price    int
}

func network(t *testing.T, routes ...route) *flights.Network {
	t.Helper()
	net := flights.New()
	for _, r := range routes {
		if err := net.AddRoute(r.from, r.to, r.price); err != nil {
			t.Fatalf("AddRoute(%q, %q, %d) failed: %v", r.from, r.to, r.price, err)
		}
	}
	return net
}

func example(t *testing.T) *flights.Network {
	t.Helper()
	net := network(t, route{"LIS", "MAD", 40}, route{"MAD", "PAR", 60}, route{"LIS", "PAR", 150},
		route{"PAR", "BER", 50}, route{"LIS", "LON", 70}, route{"LON", "BER", 120})
	if err := net.AddAirport("OSL"); err != nil {
		t.Fatalf("AddAirport failed: %v", err)
	}
	return net
}

func TestTheExampleOfTheReadme(t *testing.T) {
	net := example(t)
	check(t, "Connected BER LIS", must(net.Connected("BER", "LIS")), true)
	check(t, "Connected LIS OSL", must(net.Connected("LIS", "OSL")), false)
	check(t, "Cheapest LIS BER", must(net.Cheapest("LIS", "BER")), 150)
	check(t, "Cheapest BER LIS", must(net.Cheapest("BER", "LIS")), -1)
	check(t, "CheapestWithin LIS BER 2", must(net.CheapestWithin("LIS", "BER", 2)), 190)
	check(t, "CheapestWithin LIS BER 1", must(net.CheapestWithin("LIS", "BER", 1)), -1)
	check(t, "Suggest L 5", must(net.Suggest("L", 5)), []string{"LIS", "LON"})
	check(t, "NetworkCost", net.NetworkCost(), -1)
}

func TestNetworkCostOnceEveryAirportIsReachable(t *testing.T) {
	net := example(t)
	if err := net.AddRoute("OSL", "BER", 90); err != nil {
		t.Fatalf("AddRoute failed: %v", err)
	}
	check(t, "NetworkCost", net.NetworkCost(), 40+60+50+70+90)
}

func TestBadInputIsRefused(t *testing.T) {
	net := example(t)
	if net.AddRoute("LIS", "LIS", 10) == nil {
		t.Error("a route from an airport to itself was accepted")
	}
	if net.AddRoute("LIS", "MAD", -1) == nil {
		t.Error("a negative price was accepted")
	}
	if net.AddAirport("lis") == nil {
		t.Error("a code in lower case was accepted")
	}
	if _, err := net.Cheapest("LIS", "NYC"); err == nil {
		t.Error("an unknown airport was accepted")
	}
}
