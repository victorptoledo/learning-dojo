package dojo_test

import (
	"maps"
	"math"
	"slices"
	"testing"

	"dojo/fitness"
)

func wantMetrics(t *testing.T, got fitness.Metrics, ca, ce int, i, a, d float64) {
	t.Helper()
	near := func(x, y float64) bool { return math.Abs(x-y) < 1e-9 }
	if got.Afferent != ca || got.Efferent != ce || !near(got.Instability, i) || !near(got.Abstractness, a) || !near(got.Distance, d) {
		t.Errorf("metrics = %+v, want Ca=%d Ce=%d I=%.3f A=%.3f D=%.3f", got, ca, ce, i, a, d)
	}
}

func TestMartinsMetricsForThreeComponents(t *testing.T) {
	graph := fitness.Graph{
		"p/web":         {"p/api", "p/core/orders"},
		"p/api":         {"errors"},
		"p/api/values":  {},
		"p/core/orders": {"ambient", "fmt", "p/api", "p/api/values"},
		"p/core/tax":    {"p/api/values"},
	}
	types := map[string]fitness.TypeCount{
		"p/api": {Interfaces: 1, Types: 1}, "p/api/values": {Types: 1}, "p/core/orders": {Types: 3}, "p/web": {Types: 1},
	}
	metrics := fitness.Measure(graph, types, "p")
	if got := slices.Sorted(maps.Keys(metrics)); !slices.Equal(got, []string{"p/api", "p/core", "p/web"}) {
		t.Fatalf("components = %q", got)
	}
	if got := metrics["p/api"].Component; got != "p/api" {
		t.Errorf("Component = %q, want p/api", got)
	}
	wantMetrics(t, metrics["p/api"], 3, 0, 0, 0.5, 0.5)
	wantMetrics(t, metrics["p/core"], 1, 2, 2.0/3, 0, 1.0/3)
	wantMetrics(t, metrics["p/web"], 0, 2, 1, 0, 0)
}

func TestAnIsolatedComponentWithoutTypesHasZeroInstabilityAndAbstractness(t *testing.T) {
	metrics := fitness.Measure(fitness.Graph{"q/alone": {"strings"}}, map[string]fitness.TypeCount{}, "q")
	wantMetrics(t, metrics["q/alone"], 0, 0, 0, 0, 1)
}

func TestEachPackageCountsOnceHoweverManyUsesItHas(t *testing.T) {
	graph := fitness.Graph{"r/a/one": {"r/b/x", "r/b/y"}, "r/a/two": {"r/b/x"}, "r/b/x": {}, "r/b/y": {}}
	types := map[string]fitness.TypeCount{"r/b/x": {Interfaces: 2, Types: 2}, "r/a/one": {Types: 1}}
	metrics := fitness.Measure(graph, types, "r")
	wantMetrics(t, metrics["r/a"], 0, 2, 1, 0, 0)
	wantMetrics(t, metrics["r/b"], 2, 0, 0, 1, 0)
}
