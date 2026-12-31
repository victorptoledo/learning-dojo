package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func TestHexagonalViolationsOnSmallGraphs(t *testing.T) {
	cases := []struct {
		name  string
		graph fitness.Graph
		want  []string
	}{
		{"a clean hexagon", fitness.Graph{
			"a/domain": {"time", "a/domain/money"}, "a/application": {"a/domain", "time"},
			"a/adapters": {"a/domain", "ambient"}, "a": {"a/adapters", "a/application", "ambient"},
		}, nil},
		{"the domain uses neither the application nor the outer ring", fitness.Graph{
			"a/domain/policy": {"a/application", "a/adapters/db", "a", "a/domain"},
		}, []string{"a/domain/policy -> a", "a/domain/policy -> a/adapters/db", "a/domain/policy -> a/application"}},
		{"the application uses no adapter and not the composition root", fitness.Graph{
			"a/application": {"a/adapters", "a", "a/domain"}, "a/application/returns": {"a/adapters/db"},
		}, []string{"a/application -> a", "a/application -> a/adapters", "a/application/returns -> a/adapters/db"}},
		{"the core does not touch the console or the clock", fitness.Graph{
			"a/domain": {"ambient"}, "a/application": {"ambient", "fmt"}, "a": {"ambient"},
		}, []string{"a/application -> ambient", "a/domain -> ambient"}},
		{"names that only start alike", fitness.Graph{
			"a/application": {"a/domainextra", "a/adaptersx", "b"}, "a/domainx": {"a/adapters"},
		}, nil},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if got := fitness.HexagonalViolations(c.graph, "a"); !slices.Equal(got, c.want) {
				t.Errorf("violations = %v, want %v", got, c.want)
			}
		})
	}
}
