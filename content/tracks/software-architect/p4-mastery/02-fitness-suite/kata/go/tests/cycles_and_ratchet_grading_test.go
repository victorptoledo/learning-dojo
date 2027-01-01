package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func TestFindCycles(t *testing.T) {
	for _, c := range []struct {
		name  string
		graph fitness.Graph
		want  [][]string
	}{
		{"a line has no cycle", fitness.Graph{"a": {"b"}, "b": {"c"}, "c": {}}, nil},
		{"a long cycle is one group", fitness.Graph{"z": {"y"}, "y": {"x"}, "x": {"w", "z"}, "w": {}}, [][]string{{"x", "y", "z"}}},
		{
			"two separate cycles are sorted by their first name",
			fitness.Graph{"m": {"n"}, "n": {"b", "m"}, "b": {"a"}, "a": {"b"}, "q": {"m"}},
			[][]string{{"a", "b"}, {"m", "n"}},
		},
		{"a target missing from the keys is not a problem", fitness.Graph{"a": {"elsewhere"}}, nil},
	} {
		t.Run(c.name, func(t *testing.T) {
			if got := fitness.FindCycles(c.graph); !slices.EqualFunc(got, c.want, slices.Equal) {
				t.Errorf("FindCycles = %q, want %q", got, c.want)
			}
		})
	}
}

func TestTheRatchetFailsOnlyOnNewViolations(t *testing.T) {
	for _, c := range []struct {
		name                              string
		baseline, current, newOnes, fixed []string
	}{
		{"the same violations", []string{"x", "y"}, []string{"y", "x"}, nil, nil},
		{"fewer violations", []string{"x", "y", "a"}, []string{"y"}, nil, []string{"a", "x"}},
		{"more violations", []string{"x"}, []string{"x", "q", "b"}, []string{"b", "q"}, nil},
	} {
		t.Run(c.name, func(t *testing.T) {
			got := fitness.Ratchet(c.baseline, c.current)
			if !slices.Equal(got.NewViolations, c.newOnes) || !slices.Equal(got.Fixed, c.fixed) {
				t.Errorf("Ratchet = %+v, want new %q and fixed %q", got, c.newOnes, c.fixed)
			}
			if got.Passes() != (len(c.newOnes) == 0) {
				t.Errorf("Passes() = %v", got.Passes())
			}
		})
	}
}

func TestTheRatchetLeavesItsInputAlone(t *testing.T) {
	baseline, current := []string{"y", "x"}, []string{"q", "b"}
	fitness.Ratchet(baseline, current)
	if !slices.Equal(baseline, []string{"y", "x"}) || !slices.Equal(current, []string{"q", "b"}) {
		t.Errorf("the slices passed in changed: %q, %q", baseline, current)
	}
}
