package dojo_test

import (
	"slices"
	"strings"
	"testing"

	"dojo/fitness"
)

func TestStructureTheDomainUsesNothingFromApplicationOrInfra(t *testing.T) {
	broken := fitness.Violations(fitness.Scan("dojo/shop"), "dojo/shop/domain", "dojo/shop/application", "dojo/shop/infra")
	if len(broken) != 0 {
		t.Errorf("the domain rule is broken:\n%s", strings.Join(broken, "\n"))
	}
}

func TestARuleFindsUsesOfANestedPackage(t *testing.T) {
	graph := fitness.Graph{"a/domain": {"a/infra/db", "strings"}, "a/infra/db": {}}
	got := fitness.Violations(graph, "a/domain", "a/infra")
	if want := []string{"a/domain -> a/infra/db"}; !slices.Equal(got, want) {
		t.Errorf("Violations = %v, want %v", got, want)
	}
}
