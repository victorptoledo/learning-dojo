package dp

import (
	"slices"
)

// Mod keeps the number of paths small.
const Mod = 1_000_000_007

// GridPaths is the number of paths, right or down, from corner to corner, modulo Mod.
func GridPaths(blocked [][]bool) int {
	row := make([]int, len(blocked[0]))
	row[0] = 1 // as if we came into the start from above
	for _, walls := range blocked {
		fromLeft := 0
		for c, wall := range walls {
			fromLeft = (row[c] + fromLeft) % Mod
			if wall {
				fromLeft = 0
			}
			row[c] = fromLeft
		}
	}
	return row[len(row)-1]
}

// EditDistance is the fewest insertions, deletions and substitutions that turn a into b.
func EditDistance(a, b string) int {
	long, short := []rune(a), []rune(b)
	if len(long) < len(short) {
		long, short = short, long
	}
	previous, current := make([]int, len(short)+1), make([]int, len(short)+1)
	for j := range previous {
		previous[j] = j
	}
	for i, x := range long {
		current[0] = i + 1
		for j, y := range short {
			substitute := previous[j]
			if x != y {
				substitute++
			}
			current[j+1] = min(substitute, previous[j+1]+1, current[j]+1)
		}
		previous, current = current, previous
	}
	return previous[len(short)]
}

// LongestIncreasingSubsequence is the length of the longest strictly increasing subsequence.
func LongestIncreasingSubsequence(values []int) int {
	var tails []int // tails[k]: the smallest end of an increasing run of length k + 1
	for _, value := range values {
		i, _ := slices.BinarySearch(tails, value) // the first tail >= value
		if i == len(tails) {
			tails = append(tails, value)
		} else {
			tails[i] = value
		}
	}
	return len(tails)
}

// Knapsack is the largest total value within the capacity, each item at most once.
func Knapsack(weights, values []int, capacity int) int {
	best := make([]int, capacity+1)
	for item, weight := range weights {
		for c := capacity; c >= weight; c-- { // high to low: each item once
			best[c] = max(best[c], best[c-weight]+values[item])
		}
	}
	return best[capacity]
}

// MinCoins is the fewest coins that sum to the amount, or -1.
func MinCoins(coins []int, amount int) int {
	unreachable := amount + 1 // more coins than any real answer
	fewest := slices.Repeat([]int{unreachable}, amount+1)
	fewest[0] = 0
	for _, coin := range coins {
		for a := coin; a <= amount; a++ { // low to high: each coin many times
			fewest[a] = min(fewest[a], fewest[a-coin]+1)
		}
	}
	if fewest[amount] == unreachable {
		return -1
	}
	return fewest[amount]
}

// WordBreak tells whether the text can be split into words.
func WordBreak(text string, words []string) bool {
	dictionary, longest := map[string]bool{}, 0
	for _, word := range words {
		dictionary[word] = true
		longest = max(longest, len(word))
	}
	can := make([]bool, len(text)+1) // can[i]: the first i bytes can be split
	can[0] = true
	for end := 1; end <= len(text); end++ {
		for start := max(0, end-longest); start < end && !can[end]; start++ {
			can[end] = can[start] && dictionary[text[start:end]]
		}
	}
	return can[len(text)]
}
