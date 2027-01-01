package sequences_test

import (
	"fmt"
	"math/rand"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/sequences"
)

const big = 200_000

// subarrays returns every contiguous, non-empty subarray: slow, but obviously right.
func subarrays[T any](values []T) [][]T {
	var out [][]T
	for i := range values {
		for j := i + 1; j <= len(values); j++ {
			out = append(out, values[i:j])
		}
	}
	return out
}

func randomSlice(random *rand.Rand, low, high int) []int {
	values := make([]int, random.Intn(12))
	for i := range values {
		values[i] = low + random.Intn(high-low+1)
	}
	return values
}

func sum(values []int) (total int) {
	for _, value := range values {
		total += value
	}
	return total
}

func repeat(value, count int) []int { return slices.Repeat([]int{value}, count) }

// ---- small inputs against slow answers ----

func slowPair(values []int, target int) (int, int, bool) {
	for i := range values {
		for j := len(values) - 1; j > i; j-- {
			if values[i]+values[j] == target {
				return i, j, true
			}
		}
	}
	return 0, 0, false
}

func TestPairWithSumMatchesOnSmallRandomInputs(t *testing.T) {
	random := rand.New(rand.NewSource(1))
	for range 500 {
		values, target := randomSlice(random, -10, 9), random.Intn(30)-15
		slices.Sort(values)
		wantI, wantJ, want := slowPair(values, target)
		i, j, found := sequences.PairWithSum(values, target)
		if found != want || found && (i != wantI || j != wantJ) {
			t.Fatalf("PairWithSum(%v, %d) = %d, %d, %v; want %d, %d, %v", values, target, i, j, found, wantI, wantJ, want)
		}
	}
	if _, _, found := sequences.PairWithSum(nil, 0); found {
		t.Error("a pair was found in an empty slice")
	}
}

func TestLongestUniqueRunMatchesOnSmallRandomInputs(t *testing.T) {
	random := rand.New(rand.NewSource(2))
	for text, want := range map[string]int{"": 0, "aaaa": 1, "pwwkew": 3, "abba": 2, "éèéè": 2} {
		check(t, fmt.Sprintf("LongestUniqueRun(%q)", text), sequences.LongestUniqueRun(text), want)
	}
	for range 500 {
		text := make([]rune, random.Intn(15))
		for i := range text {
			text[i] = 'a' + rune(random.Intn(5))
		}
		want := 0
		for _, run := range subarrays(text) {
			distinct := map[rune]bool{}
			for _, char := range run {
				distinct[char] = true
			}
			if len(distinct) == len(run) {
				want = max(want, len(run))
			}
		}
		check(t, fmt.Sprintf("LongestUniqueRun(%q)", string(text)), sequences.LongestUniqueRun(string(text)), want)
	}
}

func TestNextGreaterMatchesOnSmallRandomInputs(t *testing.T) {
	random := rand.New(rand.NewSource(3))
	for range 500 {
		values := randomSlice(random, 0, 5)
		want := repeat(-1, len(values))
		for i, value := range values {
			if j := slices.IndexFunc(values[i:], func(other int) bool { return other > value }); j >= 0 {
				want[i] = values[i+j]
			}
		}
		if got := sequences.NextGreater(values); !slices.Equal(got, want) {
			t.Fatalf("NextGreater(%v) = %v, want %v", values, got, want)
		}
	}
}

func TestBalancedBrackets(t *testing.T) {
	for _, text := range []string{"", "no brackets at all", "{[()()]}([])"} {
		check(t, fmt.Sprintf("Balanced(%q)", text), sequences.Balanced(text), true)
	}
	for _, text := range []string{"((", "))", "(]", "([)]", "}{", "a(b)c)"} {
		check(t, fmt.Sprintf("Balanced(%q)", text), sequences.Balanced(text), false)
	}
}

func TestSubarraySumsMatchOnSmallRandomInputs(t *testing.T) {
	random := rand.New(rand.NewSource(4))
	check(t, "CountSubarraysWithSum", sequences.CountSubarraysWithSum([]int{3, -3, 3, -3}, 0), 4)
	check(t, "CountSubarraysWithSum(nil)", sequences.CountSubarraysWithSum(nil, 0), 0)
	for range 500 {
		values, k, want := randomSlice(random, -3, 3), random.Intn(7)-3, 0
		for _, run := range subarrays(values) {
			if sum(run) == k {
				want++
			}
		}
		check(t, fmt.Sprintf("CountSubarraysWithSum(%v, %d)", values, k), sequences.CountSubarraysWithSum(values, k), want)
	}
}

func TestShortestWindowMatchesOnSmallRandomInputs(t *testing.T) {
	random := rand.New(rand.NewSource(5))
	check(t, "ShortestWindowWithSum", sequences.ShortestWindowWithSum([]int{1, 1, 1}, 10), 0)
	check(t, "ShortestWindowWithSum", sequences.ShortestWindowWithSum([]int{1, 9, 1}, 9), 1)
	for range 500 {
		values, atLeast, want := randomSlice(random, 1, 7), 1+random.Intn(30), 0
		for _, run := range subarrays(values) {
			if sum(run) >= atLeast && (want == 0 || len(run) < want) {
				want = len(run)
			}
		}
		check(t, fmt.Sprintf("ShortestWindowWithSum(%v, %d)", values, atLeast), sequences.ShortestWindowWithSum(values, atLeast), want)
	}
}

// ---- large inputs: only linear answers finish in time ----

func TestLargeInputsAreLinear(t *testing.T) {
	evens, decreasing, ones := make([]int, big), make([]int, big), repeat(1, big)
	for i := range big {
		evens[i], decreasing[i] = 2*i, big-i
	}
	decreasing[big-1], ones[big-1] = big+1, 1_000
	distinct := make([]rune, 50_000)
	for i := range distinct {
		distinct[i] = rune(0x100 + i)
	}
	for name, work := range map[string]func(t *testing.T){
		"PairWithSum": func(t *testing.T) {
			_, _, found := sequences.PairWithSum(evens, 1)
			check(t, "an odd sum of even numbers", found, false)
			i, j, _ := sequences.PairWithSum(evens, 4*big-6)
			check(t, "the last pair", []int{i, j}, []int{big - 2, big - 1})
		},
		"LongestUniqueRun": func(t *testing.T) {
			check(t, "50 runes repeated", sequences.LongestUniqueRun(strings.Repeat(string(distinct[:50]), big/50)), 50)
			check(t, "distinct runes", sequences.LongestUniqueRun(string(distinct)), 50_000)
		},
		"NextGreater": func(t *testing.T) {
			answer := sequences.NextGreater(decreasing)
			check(t, "the first and the last", []int{answer[0], answer[big-1]}, []int{big + 1, -1})
		},
		"Balanced": func(t *testing.T) {
			text := strings.Repeat("([{", big) + strings.Repeat("}])", big)
			check(t, "deeply nested brackets", sequences.Balanced(text), true)
		},
		"CountSubarraysWithSum": func(t *testing.T) {
			check(t, "all zeros", sequences.CountSubarraysWithSum(make([]int, big), 0), big*(big+1)/2)
		},
		"ShortestWindowWithSum": func(t *testing.T) {
			check(t, "one big value", sequences.ShortestWindowWithSum(ones, 1_000), 1)
			check(t, "half of the values", sequences.ShortestWindowWithSum(ones, big/2+999), big/2)
		},
	} {
		t.Run(name, func(t *testing.T) {
			within(t, 3*time.Second, func() { work(t) })
		})
	}
}
