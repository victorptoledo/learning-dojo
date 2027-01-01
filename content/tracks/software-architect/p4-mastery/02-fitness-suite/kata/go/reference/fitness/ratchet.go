package fitness

import (
	"slices"
)

// Ratchet lets known violations stay, and fails on new ones.
func Ratchet(baseline, current []string) RatchetResult {
	return RatchetResult{NewViolations: without(current, baseline), Fixed: without(baseline, current)}
}

// without returns the lines that are not in known, sorted.
func without(lines, known []string) []string {
	var left []string
	for _, line := range lines {
		if !slices.Contains(known, line) {
			left = append(left, line)
		}
	}
	slices.Sort(left)
	return left
}
