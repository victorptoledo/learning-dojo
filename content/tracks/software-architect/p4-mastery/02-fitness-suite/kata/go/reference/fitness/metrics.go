package fitness

import (
	"math"
)

// Measure returns Robert C. Martin's metrics of every component that holds a scanned package.
func Measure(graph Graph, types map[string]TypeCount, root string) map[string]Metrics {
	result := map[string]Metrics{}
	for component := range Components(graph, root) {
		result[component] = measure(component, graph, types, root)
	}
	return result
}

func measure(component string, graph Graph, types map[string]TypeCount, root string) Metrics {
	users, used := map[string]bool{}, map[string]bool{}
	var count TypeCount
	for pkg, imports := range graph {
		inside := ComponentOf(pkg, root) == component
		if inside {
			count.Interfaces += types[pkg].Interfaces
			count.Types += types[pkg].Types
		}
		for _, target := range imports {
			if _, scanned := graph[target]; !scanned {
				continue
			}
			switch targetInside := ComponentOf(target, root) == component; {
			case inside && !targetInside:
				used[target] = true
			case !inside && targetInside:
				users[pkg] = true
			}
		}
	}
	metrics := Metrics{
		Component:    component,
		Afferent:     len(users),
		Efferent:     len(used),
		Instability:  ratio(len(used), len(users)+len(used)),
		Abstractness: ratio(count.Interfaces, count.Types),
	}
	metrics.Distance = math.Abs(metrics.Abstractness + metrics.Instability - 1)
	return metrics
}

func ratio(part, whole int) float64 {
	if whole == 0 {
		return 0
	}
	return float64(part) / float64(whole)
}
