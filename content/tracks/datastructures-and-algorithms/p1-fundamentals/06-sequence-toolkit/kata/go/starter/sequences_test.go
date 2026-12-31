package sequences_test

import (
	"reflect"
	"testing"

	"dojo/sequences"
)

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func TestTheExamplesOfTheReadme(t *testing.T) {
	i, j, found := sequences.PairWithSum([]int{1, 2, 4, 4, 7, 11}, 8)
	check(t, "PairWithSum", []any{i, j, found}, []any{0, 4, true})
	check(t, "LongestUniqueRun", sequences.LongestUniqueRun("abcabcbb"), 3)
	check(t, "NextGreater", sequences.NextGreater([]int{2, 1, 2, 4, 3}), []int{4, 2, 4, -1, -1})
	check(t, "Balanced f(a[i]) { return; }", sequences.Balanced("f(a[i]) { return; }"), true)
	check(t, "Balanced ([)]", sequences.Balanced("([)]"), false)
	check(t, "CountSubarraysWithSum", sequences.CountSubarraysWithSum([]int{1, 1, 1}, 2), 2)
	check(t, "ShortestWindowWithSum", sequences.ShortestWindowWithSum([]int{2, 3, 1, 2, 4, 3}, 7), 2)
}
