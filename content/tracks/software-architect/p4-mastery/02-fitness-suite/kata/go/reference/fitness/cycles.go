package fitness

import (
	"maps"
	"slices"
)

// FindCycles returns the groups of two or more components that all reach each other, sorted.
func FindCycles(components Graph) [][]string {
	reach := map[string]map[string]bool{}
	for component := range components {
		reach[component] = reachable(components, component)
	}
	var cycles [][]string
	grouped := map[string]bool{}
	for _, component := range slices.Sorted(maps.Keys(components)) {
		if grouped[component] {
			continue
		}
		group := []string{component}
		for other := range reach[component] {
			if other != component && reach[other][component] {
				group = append(group, other)
				grouped[other] = true
			}
		}
		if len(group) > 1 {
			slices.Sort(group)
			cycles = append(cycles, group)
		}
	}
	return cycles
}

func reachable(graph Graph, start string) map[string]bool {
	seen := map[string]bool{}
	todo := []string{start}
	for len(todo) > 0 {
		next := todo[len(todo)-1]
		todo = todo[:len(todo)-1]
		for _, used := range graph[next] {
			if !seen[used] {
				seen[used] = true
				todo = append(todo, used)
			}
		}
	}
	return seen
}
