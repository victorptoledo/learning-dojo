package fitness

import (
	"fmt"
	"slices"
	"strings"
)

// Violations returns every violation of the shop's three rules (see the README), sorted.
func Violations(graph Graph) []string {
	const port = "dojo/shop/pricing"
	var found []string
	for pkg, uses := range graph {
		isRoot := pkg == "dojo/shop"
		for _, target := range uses {
			for rule, broken := range map[string]bool{
				"legacy": !isRoot && !isIn(pkg, port+"/legacy") && isIn(target, "dojo/legacy"),
				"modern": isIn(pkg, port+"/modern") && (isIn(target, port+"/legacy") || isIn(target, port+"/strangler")),
				"api":    !isRoot && !isIn(pkg, port) && strings.HasPrefix(target, port+"/"),
			} {
				if broken {
					found = append(found, fmt.Sprintf("%s: %s -> %s", rule, pkg, target))
				}
			}
		}
	}
	slices.Sort(found)
	return found
}

func isIn(pkg, folder string) bool {
	return pkg == folder || strings.HasPrefix(pkg, folder+"/")
}
