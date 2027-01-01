package routes_test

import (
	"fmt"
	"reflect"
	"testing"

	"dojo/routes"
)

// must turns (answer, error) into the answer, and panics on an error.
func must[T any](answer T, err error) T {
	if err != nil {
		panic(fmt.Sprintf("unexpected error: %v", err))
	}
	return answer
}

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func TestUnionFindMergesSets(t *testing.T) {
	sets := routes.NewUnionFind(4)
	check(t, "Union(0, 1)", sets.Union(0, 1), true)
	check(t, "Connected(0, 1)", sets.Connected(0, 1), true)
	check(t, "Components()", sets.Components(), 3)
}

func TestSmallGraphs(t *testing.T) {
	check(t, "GridDistance", must(routes.GridDistance([]string{"S.#.", ".##E", "...."})), 6)
	edges := []routes.Edge{{0, 1, 4}, {0, 2, 1}, {2, 1, 2}, {1, 3, 1}}
	check(t, "ShortestDistances", must(routes.ShortestDistances(4, edges, 0)), []int{0, 3, 1, 4})
	check(t, "ShortestPath", must(routes.ShortestPath(4, edges, 0, 3)), []int{0, 2, 1, 3})
	check(t, "MinimumSpanningTree", must(routes.MinimumSpanningTree(4, edges)), 4)
}
