package dojo_test

import (
	"strings"
	"testing"

	"dojo/fitness"
)

func TestStructureTheLibraryKeepsTheDependencyRule(t *testing.T) {
	if broken := fitness.HexagonalViolations(fitness.Scan("dojo/library"), "dojo/library"); len(broken) != 0 {
		t.Errorf("the dependency rule is broken:\n%s", strings.Join(broken, "\n"))
	}
}
