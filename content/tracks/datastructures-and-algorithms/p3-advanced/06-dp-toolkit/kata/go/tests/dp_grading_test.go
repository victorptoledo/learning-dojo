package dp_test

import (
	"fmt"
	"math/rand"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/dp"
)

const limit = 4 * time.Second

func numbers(random *rand.Rand, length, low, high int) []int {
	values := make([]int, length)
	for i := range values {
		values[i] = low + random.Intn(high-low)
	}
	return values
}

func randomText(random *rand.Rand, length int) string {
	text := make([]byte, length)
	for i := range text {
		text[i] = "abc"[random.Intn(3)]
	}
	return string(text)
}

func grid(rows, columns int) [][]bool {
	blocked := make([][]bool, rows)
	for r := range blocked {
		blocked[r] = make([]bool, columns)
	}
	return blocked
}

// ---- brute force references for small inputs ----

func slowPaths(blocked [][]bool, r, c int) int {
	switch {
	case r == len(blocked) || c == len(blocked[0]) || blocked[r][c]:
		return 0
	case r == len(blocked)-1 && c == len(blocked[0])-1:
		return 1
	}
	return slowPaths(blocked, r+1, c) + slowPaths(blocked, r, c+1)
}

func slowEdit(a, b string) int {
	switch {
	case a == "" || b == "":
		return len(a) + len(b)
	case a[0] == b[0]:
		return slowEdit(a[1:], b[1:])
	}
	return 1 + min(slowEdit(a[1:], b[1:]), slowEdit(a[1:], b), slowEdit(a, b[1:]))
}

func slowLis(values []int, last int) int {
	if len(values) == 0 {
		return 0
	}
	best := slowLis(values[1:], last)
	if values[0] > last {
		best = max(best, 1+slowLis(values[1:], values[0]))
	}
	return best
}

func slowKnapsack(weights, values []int, capacity int) int {
	if len(weights) == 0 {
		return 0
	}
	best := slowKnapsack(weights[1:], values[1:], capacity)
	if weights[0] <= capacity {
		best = max(best, values[0]+slowKnapsack(weights[1:], values[1:], capacity-weights[0]))
	}
	return best
}

func slowCoins(coins []int, amount int) int {
	if amount == 0 {
		return 0
	}
	best := -1
	for _, coin := range coins {
		if coin > amount {
			continue
		}
		if rest := slowCoins(coins, amount-coin); rest >= 0 && (best < 0 || rest+1 < best) {
			best = rest + 1
		}
	}
	return best
}

func slowBreak(text string, words []string) bool {
	return text == "" || slices.ContainsFunc(words, func(word string) bool {
		rest, found := strings.CutPrefix(text, word)
		return found && slowBreak(rest, words)
	})
}

// ---- small inputs ----

func TestGridPathsMatchBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(61))
	for range 300 {
		blocked := grid(1+random.Intn(6), 1+random.Intn(6))
		for _, row := range blocked {
			for c := range row {
				row[c] = random.Intn(4) == 0
			}
		}
		check(t, fmt.Sprintf("GridPaths(%v)", blocked), dp.GridPaths(blocked), slowPaths(blocked, 0, 0))
	}
	check(t, "GridPaths of one open cell", dp.GridPaths([][]bool{{false}}), 1)
	check(t, "GridPaths of one blocked cell", dp.GridPaths([][]bool{{true}}), 0)
}

func TestEditDistanceMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(62))
	for range 300 {
		a, b := randomText(random, random.Intn(7)), randomText(random, random.Intn(7))
		check(t, fmt.Sprintf("EditDistance(%q, %q)", a, b), dp.EditDistance(a, b), slowEdit(a, b))
	}
	check(t, "EditDistance of nothing", dp.EditDistance("", ""), 0)
	check(t, `EditDistance("maçã", "maca")`, dp.EditDistance("maçã", "maca"), 2)
}

func TestLisMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(63))
	for range 300 {
		values := numbers(random, random.Intn(12), 0, 6)
		check(t, fmt.Sprintf("LongestIncreasingSubsequence(%v)", values), dp.LongestIncreasingSubsequence(values), slowLis(values, -1))
	}
	check(t, "LongestIncreasingSubsequence of equal values", dp.LongestIncreasingSubsequence([]int{5, 5, 5}), 1)
}

func TestKnapsackMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(64))
	for range 300 {
		size, capacity := random.Intn(10), random.Intn(30)
		weights, values := numbers(random, size, 0, 10), numbers(random, size, 0, 20)
		check(t, fmt.Sprintf("Knapsack(%v, %v, %d)", weights, values, capacity), dp.Knapsack(weights, values, capacity), slowKnapsack(weights, values, capacity))
	}
}

func TestMinCoinsMatchesBruteForceAndBeatsGreedy(t *testing.T) {
	random := rand.New(rand.NewSource(65))
	for range 300 {
		coins, amount := numbers(random, 1+random.Intn(3), 2, 9), random.Intn(20)
		check(t, fmt.Sprintf("MinCoins(%v, %d)", coins, amount), dp.MinCoins(coins, amount), slowCoins(coins, amount))
	}
	check(t, "MinCoins([1 3 4], 6)", dp.MinCoins([]int{1, 3, 4}, 6), 2)
	check(t, "MinCoins([2], 3)", dp.MinCoins([]int{2}, 3), -1)
	check(t, "MinCoins([7], 0)", dp.MinCoins([]int{7}, 0), 0)
}

func TestWordBreakMatchesBruteForce(t *testing.T) {
	random := rand.New(rand.NewSource(66))
	for range 300 {
		words := make([]string, 3)
		for i := range words {
			words[i] = randomText(random, 1+random.Intn(3))
		}
		text := randomText(random, random.Intn(11))
		check(t, fmt.Sprintf("WordBreak(%q, %q)", text, words), dp.WordBreak(text, words), slowBreak(text, words))
	}
	check(t, "WordBreak of the empty text", dp.WordBreak("", []string{"a"}), true)
	check(t, "WordBreak without words", dp.WordBreak("a", nil), false)
}

// ---- large inputs ----

func TestALargeOpenGridNeedsATable(t *testing.T) {
	open, wall := grid(1_500, 1_500), grid(1_500, 1_500)
	for c := range wall[700] {
		wall[700][c] = true
	}
	within(t, limit, func() {
		if paths := dp.GridPaths(open); paths <= 0 || paths >= dp.Mod {
			t.Errorf("GridPaths of a large open grid = %d", paths)
		}
		check(t, "GridPaths behind a wall", dp.GridPaths(wall), 0)
		check(t, "GridPaths of a corridor", dp.GridPaths(grid(2, 2_000)), 2_000)
	})
}

func TestLongStringsHaveAnEditDistance(t *testing.T) {
	a := randomText(rand.New(rand.NewSource(67)), 3_000)
	b := []byte(a)
	for i := 0; i < len(b); i += 100 {
		b[i] = 'z' // 30 substitutions
	}
	within(t, limit, func() {
		check(t, "EditDistance after 30 substitutions", dp.EditDistance(a, string(b)), 30)
		check(t, "EditDistance to nothing", dp.EditDistance(a, ""), 3_000)
	})
}

func TestLisOfTwoHundredThousandValuesIsNLogN(t *testing.T) {
	const size = 200_000
	increasing, zigzag := make([]int, size), make([]int, size)
	for i := range size {
		increasing[i], zigzag[i] = i, i-i%2*2
	}
	within(t, limit, func() {
		check(t, "LongestIncreasingSubsequence of increasing values", dp.LongestIncreasingSubsequence(increasing), size)
		if got := dp.LongestIncreasingSubsequence(zigzag); got != size/2 && got != size/2+1 {
			t.Errorf("LongestIncreasingSubsequence of a zigzag = %d", got)
		}
	})
}

func TestKnapsackAndCoinsWithLargeCapacities(t *testing.T) {
	random := rand.New(rand.NewSource(68))
	weights, values := numbers(random, 200, 1, 1_000), numbers(random, 200, 1, 1_000)
	totalWeight, totalValue := 0, 0
	for i := range weights {
		totalWeight += weights[i]
		totalValue += values[i]
	}
	within(t, limit, func() {
		if best := dp.Knapsack(weights, values, 50_000); best <= 0 || best > totalValue {
			t.Errorf("Knapsack = %d of %d", best, totalValue)
		}
		check(t, "Knapsack when everything fits", dp.Knapsack(weights, values, totalWeight), totalValue)
		check(t, "MinCoins", dp.MinCoins([]int{7, 11, 13, 101, 997, 2_003, 5_003, 10_007}, 1_000_700), 100)
	})
}

func TestWordBreakWithManyOverlappingSplits(t *testing.T) {
	var words []string
	for length := 1; length <= 20; length++ {
		words = append(words, strings.Repeat("a", length))
	}
	text := strings.Repeat("a", 3_000)
	within(t, limit, func() {
		check(t, "WordBreak", dp.WordBreak(text, words), true)
		check(t, "WordBreak with an impossible end", dp.WordBreak(text+"b", words), false)
	})
}
