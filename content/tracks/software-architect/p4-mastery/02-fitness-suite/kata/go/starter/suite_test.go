package dojo_test

import (
	"os"
	"strings"
	"testing"

	"dojo/fitness"
)

func TestTheAppAddsNoNewViolations(t *testing.T) {
	text, err := os.ReadFile("fitness-baseline.txt")
	if err != nil {
		t.Fatal(err)
	}
	var baseline []string
	for line := range strings.Lines(string(text)) {
		if line = strings.TrimSpace(line); line != "" {
			baseline = append(baseline, line)
		}
	}
	const root = "dojo/app"
	result := fitness.Ratchet(baseline, fitness.Violations(fitness.Scan(root), fitness.ScanTypes(root), root))
	if !result.Passes() {
		t.Errorf("new violations: %q", result.NewViolations)
	}
	if len(result.Fixed) > 0 {
		t.Errorf("remove these from the baseline: %q", result.Fixed)
	}
}
