package fitness

import (
	"fmt"
	"slices"
	"strings"
)

// Violations runs the suite: component cycles, and components far from the main sequence, sorted.
func Violations(graph Graph, types map[string]TypeCount, root string) []string {
	var found []string
	for _, cycle := range FindCycles(Components(graph, root)) {
		found = append(found, "cycle: "+strings.Join(cycle, ", "))
	}
	for component, metrics := range Measure(graph, types, root) {
		if metrics.Distance > 0.7 {
			found = append(found, fmt.Sprintf("main sequence: %s D=%.2f", component, metrics.Distance))
		}
	}
	slices.Sort(found)
	return found
}
