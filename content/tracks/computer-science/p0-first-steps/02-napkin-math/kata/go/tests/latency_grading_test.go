package latency_test

import (
	"math"
	"testing"

	"dojo/latency"
)

type plan = []latency.Step

func near(got, want float64) bool {
	return math.Abs(got-want) <= 1e-9*math.Abs(want)
}

func cost(t *testing.T, p plan) float64 {
	t.Helper()
	ns, err := latency.Cost(p)
	if err != nil {
		t.Fatalf("Cost(%v): unexpected error %v", p, err)
	}
	return ns
}

func TestCostAddsCountTimesLatency(t *testing.T) {
	for _, c := range []struct {
		plan plan
		want float64
	}{
		{plan{{"ram", 10}}, 1_000},
		{plan{{"l1", 3}, {"l2", 2}, {"l3", 1}}, 3 + 8 + 15},
		{plan{{"cpu_cycle", 10}}, 3},
		{plan{{"disk_seek", 1}, {"ram", 1}, {"disk_seek", 2}}, 30_000_100},
		{nil, 0},
		{plan{{"transatlantic_round_trip", 0}}, 0},
	} {
		if got := cost(t, c.plan); !near(got, c.want) {
			t.Errorf("Cost(%v) = %v, want %v", c.plan, got, c.want)
		}
	}
}

func TestCostRejectsUnknownOperationsAndNegativeCounts(t *testing.T) {
	for _, p := range []plan{{{"quantum_leap", 1}}, {{"ram", -1}}} {
		if _, err := latency.Cost(p); err == nil {
			t.Errorf("Cost(%v): want an error", p)
		}
		if _, _, err := latency.Bottleneck(p); err == nil {
			t.Errorf("Bottleneck(%v): want an error", p)
		}
	}
}

func TestTheTableIsUnchanged(t *testing.T) {
	if latency.NS["ram"] != 100 || latency.NS["dc_round_trip"] != 500_000 {
		t.Errorf("NS changed: %v", latency.NS)
	}
}

func TestHumanUnits(t *testing.T) {
	for _, c := range []struct {
		ns   float64
		want string
	}{
		{0, "0 ns"}, {0.3, "0.3 ns"}, {1, "1 ns"}, {15, "15 ns"}, {999, "999 ns"},
		{999.7, "1 µs"}, {1_000, "1 µs"}, {1_500, "1.5 µs"}, {123_456, "123 µs"},
		{999_700, "1 ms"}, {2_000_000, "2 ms"}, {150_000_000, "150 ms"},
		{1_234_567_890, "1.23 s"}, {61_000_000_000, "61 s"}, {12_345_000_000_000, "12300 s"},
	} {
		if got, err := latency.Human(c.ns); err != nil || got != c.want {
			t.Errorf("Human(%v) = %q, %v; want %q", c.ns, got, err, c.want)
		}
	}
}

func TestHumanRejectsNegativeDurations(t *testing.T) {
	if text, err := latency.Human(-1); err == nil {
		t.Errorf("Human(-1) = %q, want an error", text)
	}
}

func TestBottleneck(t *testing.T) {
	for _, c := range []struct {
		name  string
		plan  plan
		want  string
		share float64
	}{
		{"share", plan{{"dc_round_trip", 200}, {"ram", 5_000}}, "dc_round_trip", 100_000_000.0 / 100_500_000},
		{"repeats", plan{{"ssd_read_4k", 3}, {"dc_round_trip", 1}, {"ssd_read_4k", 3}}, "ssd_read_4k", 6.0 / 11},
		{"tie, l2 first", plan{{"l2", 25}, {"ram", 1}}, "l2", 0.5},
		{"tie, ram first", plan{{"ram", 1}, {"l2", 25}}, "ram", 0.5},
	} {
		t.Run(c.name, func(t *testing.T) {
			got, share, err := latency.Bottleneck(c.plan)
			if err != nil || got != c.want || !near(share, c.share) {
				t.Errorf("Bottleneck() = %q, %v, %v; want %q, %v", got, share, err, c.want, c.share)
			}
		})
	}
}

func TestAPlanThatCostsNothingHasNoBottleneck(t *testing.T) {
	for _, p := range []plan{nil, {{"ram", 0}}} {
		if got, _, err := latency.Bottleneck(p); err == nil {
			t.Errorf("Bottleneck(%v) = %q, want an error", p, got)
		}
	}
}

func TestNPlusOneVersusOneQuery(t *testing.T) {
	many := cost(t, plan{{"dc_round_trip", 200}})
	one := cost(t, plan{{"dc_round_trip", 1}, {"ram", 200}})
	slow, _ := latency.Human(many)
	fast, _ := latency.Human(one)
	if slow != "100 ms" || fast != "520 µs" || many/one <= 100 {
		t.Errorf("got %s and %s (%.0f times slower), want 100 ms and 520 µs", slow, fast, many/one)
	}
}
