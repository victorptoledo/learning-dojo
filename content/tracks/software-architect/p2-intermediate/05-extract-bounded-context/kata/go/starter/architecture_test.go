package dojo_test

import (
	"slices"
	"testing"

	"dojo/fitness"
)

func TestStructureTheContextsDoNotKnowEachOther(t *testing.T) {
	graph := fitness.Scan("dojo/shop")
	for pkg, forbidden := range map[string][]string{
		"dojo/shop/sales":     {"dojo/shop/catalog", "dojo/shop/warehouse"},
		"dojo/shop/warehouse": {"dojo/shop/catalog", "dojo/shop/sales"},
	} {
		for _, used := range forbidden {
			if slices.Contains(graph[pkg], used) {
				t.Errorf("%s must not import %s", pkg, used)
			}
		}
	}
}
