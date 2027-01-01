package search_test

import (
	"reflect"
	"testing"

	"dojo/search"
)

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func kthSmallest(t *testing.T, values []int, k int) int {
	t.Helper()
	got, err := search.KthSmallest(values, k)
	if err != nil {
		t.Fatalf("KthSmallest with k = %d failed: %v", k, err)
	}
	return got
}

func minShipCapacity(t *testing.T, weights []int, days int) int {
	t.Helper()
	got, err := search.MinShipCapacity(weights, days)
	if err != nil {
		t.Fatalf("MinShipCapacity in %d days failed: %v", days, err)
	}
	return got
}

func TestTheExamplesOfTheReadme(t *testing.T) {
	check(t, "LowerBound", search.LowerBound([]int{1, 3, 3, 3, 8}, 3), 1)
	check(t, "SearchRotated", search.SearchRotated([]int{30, 40, 50, 10, 20}, 10), 3)
	check(t, "MinShipCapacity", minShipCapacity(t, []int{3, 2, 2, 4, 1, 4}, 3), 6)
	check(t, "KthSmallest", kthSmallest(t, []int{5, 1, 3, 2, 4}, 3), 3)
	check(t, "CountInversions", search.CountInversions([]int{2, 4, 1, 3, 5}), 3)
	check(t, "CombinationSum", search.CombinationSum([]int{2, 3, 5}, 8), [][]int{{2, 2, 2, 2}, {2, 3, 3}, {3, 5}})
}
