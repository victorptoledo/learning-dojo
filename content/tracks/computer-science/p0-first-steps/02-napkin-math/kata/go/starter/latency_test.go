package latency_test

import (
	"testing"

	"dojo/latency"
)

func TestTwoHundredQueries(t *testing.T) {
	plan := []latency.Step{{"dc_round_trip", 200}, {"ram", 4_000}}
	ns, err := latency.Cost(plan)
	if err != nil || ns != 100_400_000 {
		t.Fatalf("Cost() = %v, %v; want 100400000", ns, err)
	}
	if text, err := latency.Human(ns); err != nil || text != "100 ms" {
		t.Errorf("Human(%v) = %q, %v; want 100 ms", ns, text, err)
	}
	if operation, _, err := latency.Bottleneck(plan); err != nil || operation != "dc_round_trip" {
		t.Errorf("Bottleneck() = %q, %v; want dc_round_trip", operation, err)
	}
}

func TestMicroseconds(t *testing.T) {
	if text, err := latency.Human(1500); err != nil || text != "1.5 µs" {
		t.Errorf("Human(1500) = %q, %v; want 1.5 µs", text, err)
	}
}
