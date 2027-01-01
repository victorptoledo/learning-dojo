package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func TestModuleViolationsOnSmallGraphs(t *testing.T) {
	cases := []struct {
		name  string
		graph fitness.Graph
		want  []string
	}{
		{"another module's own package is its api", fitness.Graph{
			"r/a/service": {"r/b", "r/a", "r/a/table"}, "r/b/impl": {"r/b", "r/b/table"}, "r/b": {"r/a"},
		}, nil},
		{"another module's private packages", fitness.Graph{
			"r/a/service": {"r/b/table", "r/b/deep/down"}, "r/b": {"r/a/thing"},
		}, []string{"r/a/service -> r/b/deep/down", "r/a/service -> r/b/table", "r/b -> r/a/thing"}},
		{"an api must not expose its own private packages", fitness.Graph{
			"r/a": {"r/a/rows", "strings"}, "r/a/rows": {"r/a"},
		}, []string{"r/a -> r/a/rows"}},
		{"uses outside the modules", fitness.Graph{
			"r": {"r/a/service", "r/b/impl"}, "r/a/service": {"r", "fmt", "r/shared/money"}, "r/shared/money": {"r/b/impl"}, "q/a": {"q/b/x"},
		}, nil},
		{"modules with similar names", fitness.Graph{"r/a/service": {"r/ab/thing", "r/ab", "r/abc/thing"}}, []string{"r/a/service -> r/ab/thing"}},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if got := fitness.ModuleViolations(c.graph, "r", "a", "b", "ab"); !slices.Equal(got, c.want) {
				t.Errorf("violations = %v, want %v", got, c.want)
			}
		})
	}
}
