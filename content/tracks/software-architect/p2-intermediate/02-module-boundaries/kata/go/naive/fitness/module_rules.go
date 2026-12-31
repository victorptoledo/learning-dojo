package fitness

import (
	"slices"
	"strings"
)

// ModuleViolations lists every import that crosses a module boundary other than through the
// module's own package, sorted.
func ModuleViolations(graph Graph, root string, modules ...string) []string {
	moduleOf := func(pkg string) string {
		rest, _ := strings.CutPrefix(pkg, root+"/")
		first, _, _ := strings.Cut(rest, "/")
		if rest == pkg || !slices.Contains(modules, first) {
			return ""
		}
		return root + "/" + first
	}
	var found []string
	for pkg, uses := range graph {
		ours := moduleOf(pkg)
		for _, used := range uses {
			theirs := moduleOf(used)
			if ours == "" || theirs == "" || used == theirs {
				continue
			}
			if ours != theirs || pkg == ours {
				found = append(found, pkg+" -> "+used)
			}
		}
	}
	slices.Sort(found)
	return slices.Compact(found)
}
