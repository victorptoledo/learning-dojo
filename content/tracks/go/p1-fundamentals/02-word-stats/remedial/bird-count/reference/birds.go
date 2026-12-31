// Package birds counts the birds of a walk.
package birds

import (
	"cmp"
	"slices"
)

// Sighting is a bird and how many times it was seen.
type Sighting struct {
	Bird  string
	Count int
}

// Rank counts each bird, most seen first and equal counts in alphabetical order.
func Rank(birds []string) []Sighting {
	counts := map[string]int{}
	for _, bird := range birds {
		counts[bird]++
	}
	ranked := make([]Sighting, 0, len(counts))
	for bird, count := range counts {
		ranked = append(ranked, Sighting{bird, count})
	}
	slices.SortFunc(ranked, func(a, b Sighting) int {
		return cmp.Or(cmp.Compare(b.Count, a.Count), cmp.Compare(a.Bird, b.Bird))
	})
	return ranked
}

// Runs packs equal neighbours together, in order.
func Runs(birds []string) []Sighting {
	var runs []Sighting
	for _, bird := range birds {
		if last := len(runs) - 1; last >= 0 && runs[last].Bird == bird {
			runs[last].Count++
		} else {
			runs = append(runs, Sighting{bird, 1})
		}
	}
	return runs
}

// Without returns a new slice with every bird but name.
func Without(birds []string, name string) []string {
	var kept []string
	for _, bird := range birds {
		if bird != name {
			kept = append(kept, bird)
		}
	}
	return kept
}
