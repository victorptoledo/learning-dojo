package ranges_test

import (
	"reflect"
	"testing"

	"dojo/ranges"
)

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func TestRangeAdds(t *testing.T) {
	updates := []ranges.Update{{1, 4, 10}, {3, 6, 5}, {0, 1, -2}}
	check(t, "ApplyAdds", ranges.ApplyAdds(6, updates), []int{-2, 10, 10, 15, 5, 5})
}

func TestFenwickSumsUpdatesAndSearch(t *testing.T) {
	f := ranges.NewFenwick([]int{3, 0, 4, 1, 5})
	check(t, "Sum(0, 5)", f.Sum(0, 5), 13)
	check(t, "Sum(2, 4)", f.Sum(2, 4), 5)
	check(t, "Sum(3, 3)", f.Sum(3, 3), 0)
	f.Add(1, 2) // 3, 2, 4, 1, 5
	check(t, "Sum(0, 3)", f.Sum(0, 3), 9)
	check(t, "FirstReaching(3)", f.FirstReaching(3), 0)
	check(t, "FirstReaching(4)", f.FirstReaching(4), 1)
	check(t, "FirstReaching(15)", f.FirstReaching(15), 4)
	check(t, "FirstReaching(16)", f.FirstReaching(16), -1)
}

func TestSparseMinAndMaxTree(t *testing.T) {
	values := []int{5, 2, 8, 2, 9, 1}
	sparse := ranges.NewSparseMin(values)
	check(t, "Min(0, 4)", sparse.Min(0, 4), 2)
	check(t, "Min(2, 6)", sparse.Min(2, 6), 1)
	tree := ranges.NewMaxTree(values)
	check(t, "Max(0, 6)", tree.Max(0, 6), 9)
	check(t, "ArgMax(0, 4)", tree.ArgMax(0, 4), 2)
	tree.Set(0, 9)
	check(t, "ArgMax(0, 6), where a tie goes to the first position", tree.ArgMax(0, 6), 0)
}
