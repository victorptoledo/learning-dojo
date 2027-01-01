package dojo_test

import (
	"strings"
	"testing"

	"dojo/fitness"
)

func TestStructureModulesTalkOnlyThroughTheirApis(t *testing.T) {
	broken := fitness.ModuleViolations(fitness.Scan("dojo/store"), "dojo/store", "catalog", "orders", "shipping")
	if len(broken) != 0 {
		t.Errorf("module boundaries are crossed:\n%s", strings.Join(broken, "\n"))
	}
}
