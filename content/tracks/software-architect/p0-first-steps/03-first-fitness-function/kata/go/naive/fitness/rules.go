package fitness

import (
	"slices"
	"strings"
)

// Violations lists the imports that break "packages in from use nothing in the forbidden
// packages", as "from -> to" lines, sorted and without duplicates.
func Violations(graph Graph, from string, forbidden ...string) []string {
	var found []string
	for pkg, uses := range graph {
		if !isIn(pkg, from) {
			continue
		}
		for _, used := range uses {
			if slices.ContainsFunc(forbidden, func(f string) bool { return isIn(used, f) }) {
				found = append(found, pkg+" -> "+used)
			}
		}
	}
	slices.Sort(found)
	return slices.Compact(found)
}

// isIn reports whether pkg is parent or one of the packages below it.
func isIn(pkg, parent string) bool {
	return pkg == parent || strings.HasPrefix(pkg, parent+"/")
}
