package fitness

import (
	"slices"
	"strings"
)

// HexagonalViolations lists every forbidden import under root, as sorted "from -> to" lines.
func HexagonalViolations(graph Graph, root string) []string {
	var found []string
	for pkg, uses := range graph {
		inDomain := isIn(pkg, root+"/domain")
		if !inDomain && !isIn(pkg, root+"/application") {
			continue
		}
		for _, used := range uses {
			outer := used == root || isIn(used, root+"/adapters")
			if used == "ambient" || outer || inDomain && isIn(used, root+"/application") {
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
