package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func wantViolations(t *testing.T, got []string, want ...string) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("violations = %q, want %q", got, want)
	}
}

func TestTheSuiteReportsCyclesAndComponentsFarFromTheMainSequence(t *testing.T) {
	graph := fitness.Graph{
		"s/d": {"s/c", "s/c/rules"}, "s/a": {"s/b/two"}, "s/b": {"s/a"}, "s/b/two": {}, "s/c": {}, "s/c/rules": {},
	}
	types := map[string]fitness.TypeCount{"s/c": {Types: 2}}
	wantViolations(t, fitness.Violations(graph, types, "s"), "cycle: s/a, s/b", "main sequence: s/c D=1.00")
}

func TestOnlyDistancesAboveTheLimitAreReported(t *testing.T) {
	types := map[string]fitness.TypeCount{"t/a": {Interfaces: 1, Types: 4}, "t/b": {Interfaces: 1, Types: 2}}
	found := fitness.Violations(fitness.Graph{"t/a": {}, "t/b": {}}, types, "t")
	wantViolations(t, found, "main sequence: t/a D=0.75")
}

func TestTheRealAppMatchesItsBaseline(t *testing.T) {
	const root = "dojo/app"
	types := map[string]fitness.TypeCount{}
	for pkg, count := range gradingScanTypes(root) {
		types[pkg] = fitness.TypeCount(count)
	}
	found := fitness.Violations(fitness.Graph(gradingScan(root)), types, root)
	wantViolations(t, found, "cycle: dojo/app/store, dojo/app/web")
}
