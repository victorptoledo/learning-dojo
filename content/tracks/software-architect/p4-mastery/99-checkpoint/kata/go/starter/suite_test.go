package dojo_test

import (
	"os"
	"slices"
	"strings"
	"testing"

	"dojo/fitness"
)

// readBaseline reads the ratchet's baseline: a new violation fails the build, and so does a line
// that is not a violation any more.
func readBaseline(t *testing.T) []string {
	t.Helper()
	text, err := os.ReadFile("fitness-baseline.txt")
	if err != nil {
		t.Fatal(err)
	}
	var lines []string
	for line := range strings.Lines(string(text)) {
		if line = strings.TrimSpace(line); line != "" {
			lines = append(lines, line)
		}
	}
	return lines
}

func TestNoNewViolations(t *testing.T) {
	baseline := readBaseline(t)
	for _, violation := range fitness.Violations(fitness.Scan("dojo/shop")) {
		if !slices.Contains(baseline, violation) {
			t.Errorf("new violation, fix it and do not add it to the baseline: %s", violation)
		}
	}
}

func TestTheBaselineHasNoFixedViolations(t *testing.T) {
	current := fitness.Violations(fitness.Scan("dojo/shop"))
	for _, line := range readBaseline(t) {
		if !slices.Contains(current, line) {
			t.Errorf("fixed violation, remove it from the baseline so it cannot come back: %s", line)
		}
	}
}
