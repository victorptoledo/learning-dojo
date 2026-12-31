package dp_test

import (
	"testing"

	"dojo/dp"
)

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if got != want {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func TestTheExamplesOfTheReadme(t *testing.T) {
	check(t, "GridPaths", dp.GridPaths([][]bool{{false, false, false}, {false, false, false}, {false, false, false}}), 6)
	check(t, "EditDistance", dp.EditDistance("kitten", "sitting"), 3)
	check(t, "LongestIncreasingSubsequence", dp.LongestIncreasingSubsequence([]int{10, 9, 2, 5, 3, 7, 101, 18}), 4)
	check(t, "Knapsack", dp.Knapsack([]int{1, 3, 4, 5}, []int{1, 4, 5, 7}, 7), 9)
	check(t, "MinCoins", dp.MinCoins([]int{1, 3, 4}, 6), 2)
	check(t, "WordBreak", dp.WordBreak("applepenapple", []string{"apple", "pen"}), true)
}
