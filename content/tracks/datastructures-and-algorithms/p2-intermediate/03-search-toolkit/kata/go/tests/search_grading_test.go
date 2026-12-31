package search_test

import (
	"fmt"
	"math/rand"
	"slices"
	"testing"
	"time"

	"dojo/search"
)

const limit = 3 * time.Second

func randomSlice(random *rand.Rand, length, low, high int) []int {
	values := make([]int, length)
	for i := range values {
		values[i] = low + random.Intn(high-low+1)
	}
	return values
}

func upTo(size int) []int {
	values := make([]int, size)
	for i := range values {
		values[i] = i
	}
	return values
}

func TestLowerBoundMatchesAScan(t *testing.T) {
	random := rand.New(rand.NewSource(1))
	for range 2_000 {
		values, target, want := randomSlice(random, random.Intn(10), 0, 7), random.Intn(10)-1, 0
		slices.Sort(values)
		for want < len(values) && values[want] < target {
			want++
		}
		check(t, fmt.Sprintf("LowerBound(%v, %d)", values, target), search.LowerBound(values, target), want)
	}
	check(t, "LowerBound(nil, 5)", search.LowerBound(nil, 5), 0)
}

func TestLowerBoundIsLogarithmic(t *testing.T) {
	big := upTo(10_000_000)
	within(t, limit, func() {
		for target := 9_800_000; target < len(big); target++ {
			if got := search.LowerBound(big, target); got != target {
				t.Fatalf("LowerBound(0..10M, %d) = %d", target, got)
			}
		}
	})
}

func TestSearchRotatedFindsEveryValueAtEveryRotation(t *testing.T) {
	for size := 1; size <= 12; size++ {
		for shift := range size {
			values := make([]int, size)
			for i := range values {
				values[i] = 10 * ((i + shift) % size)
			}
			for i, value := range values {
				check(t, fmt.Sprintf("SearchRotated(%v, %d)", values, value), search.SearchRotated(values, value), i)
			}
			for _, missing := range []int{5, 1_000} {
				check(t, fmt.Sprintf("SearchRotated(%v, %d)", values, missing), search.SearchRotated(values, missing), -1)
			}
		}
	}
	check(t, "SearchRotated(nil, 1)", search.SearchRotated(nil, 1), -1)
}

func TestSearchRotatedIsLogarithmic(t *testing.T) {
	size := 5_000_000
	values := upTo(size)
	values = append(values[size/3:], values[:size/3]...)
	within(t, limit, func() {
		for target := 0; target < size; target += 25 {
			if at := search.SearchRotated(values, target); at < 0 || values[at] != target {
				t.Fatalf("SearchRotated(rotated 0..5M, %d) = %d", target, at)
			}
		}
	})
}

func slowShip(weights []int, days int) int {
	for capacity := slices.Max(weights); ; capacity++ {
		used, load := 1, 0
		for _, weight := range weights {
			if load+weight > capacity {
				used++
				load = 0
			}
			load += weight
		}
		if used <= days {
			return capacity
		}
	}
}

func TestShipCapacityMatchesTryingEveryCapacity(t *testing.T) {
	random := rand.New(rand.NewSource(3))
	for range 300 {
		weights := randomSlice(random, 1+random.Intn(8), 1, 9)
		days := 1 + random.Intn(len(weights))
		check(t, fmt.Sprintf("MinShipCapacity(%v, %d)", weights, days), minShipCapacity(t, weights, days), slowShip(weights, days))
	}
	if got, err := search.MinShipCapacity([]int{1}, 0); err == nil {
		t.Errorf("MinShipCapacity in 0 days = %d, want an error", got)
	}
}

func TestShipCapacitySearchesTheAnswerNotEveryCapacity(t *testing.T) {
	weights := slices.Repeat([]int{10_000}, 200_000)
	within(t, limit, func() {
		check(t, "half the packages per day", minShipCapacity(t, weights, 2), 1_000_000_000)
		check(t, "one package per day", minShipCapacity(t, weights, 200_000), 10_000)
	})
}

func TestKthSmallestMatchesSortingAndLeavesTheInputAlone(t *testing.T) {
	random := rand.New(rand.NewSource(4))
	for range 500 {
		values := randomSlice(random, 1+random.Intn(15), -5, 4)
		before, sorted := slices.Clone(values), slices.Sorted(slices.Values(values))
		k := 1 + random.Intn(len(values))
		check(t, fmt.Sprintf("KthSmallest(%v, %d)", before, k), kthSmallest(t, values, k), sorted[k-1])
		check(t, "the input afterwards", values, before)
	}
	for _, k := range []int{0, 3} {
		if got, err := search.KthSmallest([]int{1, 2}, k); err == nil {
			t.Errorf("KthSmallest of 2 values with k = %d is %d, want an error", k, got)
		}
	}
}

func TestKthSmallestSurvivesSortedAndRepeatedInputs(t *testing.T) {
	size := 300_000
	sorted, same := upTo(size), slices.Repeat([]int{7}, size)
	within(t, limit, func() {
		for _, k := range []int{1, size / 2, size} {
			check(t, "KthSmallest of sorted values", kthSmallest(t, sorted, k), k-1)
			check(t, "KthSmallest of one repeated value", kthSmallest(t, same, k), 7)
		}
	})
}

func TestInversionsMatchCountingPairs(t *testing.T) {
	random := rand.New(rand.NewSource(5))
	for range 500 {
		values, want := randomSlice(random, random.Intn(20), 0, 5), 0
		before := slices.Clone(values)
		for i, a := range values {
			for _, b := range values[i:] {
				if a > b {
					want++
				}
			}
		}
		check(t, fmt.Sprintf("CountInversions(%v)", before), search.CountInversions(values), want)
		check(t, "the input afterwards", values, before)
	}
}

func TestInversionsAreCountedInNLogN(t *testing.T) {
	size := 300_000
	reversed := upTo(size)
	slices.Reverse(reversed)
	within(t, limit, func() {
		check(t, "CountInversions of reversed values", search.CountInversions(reversed), size*(size-1)/2)
	})
}

// numberOfWays counts the combinations that sum to the target, without listing them.
func numberOfWays(candidates []int, target int) int {
	ways := make([]int, target+1)
	ways[0] = 1
	for _, candidate := range candidates {
		for total := candidate; total <= target; total++ {
			ways[total] += ways[total-candidate]
		}
	}
	return ways[target]
}

func TestCombinationsAreCompleteValidAndOrdered(t *testing.T) {
	for _, c := range []struct {
		candidates []int
		target     int
	}{{[]int{2, 3, 5}, 8}, {[]int{7, 3, 2}, 18}, {[]int{2}, 7}, {[]int{4, 9, 6}, 30}, {[]int{3, 5, 7, 11, 13}, 60}} {
		before := slices.Clone(c.candidates)
		result := search.CombinationSum(c.candidates, c.target)
		check(t, "the input afterwards", c.candidates, before)
		check(t, fmt.Sprintf("the number of combinations of %v for %d", before, c.target), len(result), numberOfWays(before, c.target))
		for i, combination := range result {
			sum := 0
			for _, value := range combination {
				sum += value
				if !slices.Contains(before, value) {
					t.Errorf("%v uses %d", combination, value)
				}
			}
			if sum != c.target || !slices.IsSorted(combination) {
				t.Errorf("%v must be non-decreasing and sum to %d", combination, c.target)
			}
			if i > 0 && slices.Compare(result[i-1], combination) >= 0 {
				t.Errorf("%v comes before %v", result[i-1], combination)
			}
		}
	}
	if result := search.CombinationSum([]int{4, 6}, 7); len(result) != 0 {
		t.Errorf("CombinationSum([4 6], 7) = %v, want nothing", result)
	}
}
