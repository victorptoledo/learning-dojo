package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func TestViolationsOnSmallGraphs(t *testing.T) {
	cases := []struct {
		name      string
		graph     fitness.Graph
		forbidden []string
		want      []string
	}{
		{"a clean graph", fitness.Graph{"a/domain": {"a/domain/line", "strings"}, "a/infra": {"a/domain"}}, []string{"a/infra"}, nil},
		{
			"every forbidden use, sorted",
			fitness.Graph{"a/domain/price": {"a/infra/fx", "a/app"}, "a/domain": {"a/infra", "a/domain/price"}},
			[]string{"a/infra", "a/app"},
			[]string{"a/domain -> a/infra", "a/domain/price -> a/app", "a/domain/price -> a/infra/fx"},
		},
		{"overlapping forbidden packages list a use once", fitness.Graph{"a/domain": {"a/infra/db"}}, []string{"a/infra", "a/infra/db"}, []string{"a/domain -> a/infra/db"}},
		{"nested packages of both sides", fitness.Graph{"a/domain/pricing": {"a/infra/http"}}, []string{"a/infra"}, []string{"a/domain/pricing -> a/infra/http"}},
		{"a longer name is not nested", fitness.Graph{"a/domain": {"a/infrastructure"}, "a/domainx": {"a/infra"}}, []string{"a/infra"}, nil},
		{"packages outside the rule may use anything", fitness.Graph{"a": {"a/infra", "a/domain"}, "a/infra": {"a/domain"}}, []string{"a/infra"}, nil},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if got := fitness.Violations(c.graph, "a/domain", c.forbidden...); !slices.Equal(got, c.want) {
				t.Errorf("Violations = %v, want %v", got, c.want)
			}
		})
	}
}
