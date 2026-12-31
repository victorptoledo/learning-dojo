package trees_test

import (
	"cmp"
	"math"
	"math/rand"
	"slices"
	"testing"
	"time"

	"dojo/trees"
)

const limit = 4 * time.Second

func randomSlice(random *rand.Rand, length, low, high int) []int {
	values := make([]int, length)
	for i := range values {
		values[i] = low + random.Intn(high-low)
	}
	return values
}

func TestRandomOperationsMatchASortedSlice(t *testing.T) {
	random := rand.New(rand.NewSource(8))
	var expected []int // kept in ascending order
	h := trees.NewHeap(cmp.Compare[int])
	for step := range 20_000 {
		if random.Intn(3) > 0 || len(expected) == 0 {
			value := random.Intn(100)
			at, _ := slices.BinarySearch(expected, value)
			expected = slices.Insert(expected, at, value)
			h.Add(value)
		} else {
			if got, ok := h.Poll(); !ok || got != expected[0] {
				t.Fatalf("step %d: Poll = %d, %v; want %d", step, got, ok, expected[0])
			}
			expected = expected[1:]
		}
		got, ok := h.Peek()
		if h.Len() != len(expected) || ok != (len(expected) > 0) || ok && got != expected[0] {
			t.Fatalf("step %d: Peek = %d, %v with %d items; want %d items", step, got, ok, h.Len(), len(expected))
		}
	}
}

func TestAnEmptyHeapIsNotOkAndTheComparisonDecidesTheOrder(t *testing.T) {
	h := trees.NewHeap(func(a, b string) int { return cmp.Compare(len(b), len(a)) })
	if item, ok := h.Peek(); ok {
		t.Errorf("Peek on an empty heap = %q", item)
	}
	if item, ok := h.Poll(); ok {
		t.Errorf("Poll on an empty heap = %q", item)
	}
	for _, item := range []string{"a", "ccc", "bb"} {
		h.Add(item)
	}
	for _, want := range []string{"ccc", "bb", "a"} { // the longest first
		item, _ := h.Poll()
		check(t, "Poll", item, want)
	}
}

func TestHeapifyBuildsAValidHeapInLinearComparisons(t *testing.T) {
	const size = 100_000
	comparisons := 0
	counting := func(a, b int) int {
		comparisons++
		return cmp.Compare(a, b)
	}
	descending := make([]int, size)
	for i := range descending {
		descending[i] = size - i
	}
	h := trees.Heapify(descending, counting)
	if comparisons >= 3*size {
		t.Errorf("%d comparisons to build a heap of %d", comparisons, size)
	}
	check(t, "the first value of the input", descending[0], size)
	check(t, "Len", h.Len(), size)
	for want := 1; want <= 1_000; want++ {
		if got, _ := h.Poll(); got != want {
			t.Fatalf("Poll = %d, want %d", got, want)
		}
	}
	check(t, "Len of an empty heap", trees.Heapify(nil, counting).Len(), 0)
}

func TestAMillionAddsAndPollsAreFast(t *testing.T) {
	values := randomSlice(rand.New(rand.NewSource(9)), 1_000_000, 0, math.MaxInt32)
	within(t, limit, func() {
		h := trees.NewHeap(cmp.Compare[int])
		for _, value := range values {
			h.Add(value)
		}
		previous := -1
		for range values {
			next, _ := h.Poll()
			if next < previous {
				t.Fatalf("%d came after %d", next, previous)
			}
			previous = next
		}
	})
}

func TestTheLargestValuesComeLargestFirst(t *testing.T) {
	random := rand.New(rand.NewSource(10))
	for range 300 {
		values, k := randomSlice(random, random.Intn(20), -50, 50), random.Intn(25)
		before, want := slices.Clone(values), slices.Sorted(slices.Values(values))
		slices.Reverse(want)
		want = want[:min(k, len(want))]
		if got := trees.Largest(values, k); !slices.Equal(got, want) {
			t.Fatalf("Largest(%v, %d) = %v, want %v", before, k, got, want)
		}
		check(t, "the input afterwards", values, before)
	}
	big := randomSlice(random, 3_000_000, 0, math.MaxInt32)
	within(t, limit, func() { check(t, "the number of values", len(trees.Largest(big, 10)), 10) })
}

func TestMergeSortedMergesEverything(t *testing.T) {
	random := rand.New(rand.NewSource(12))
	lists := [][]int{{}}
	for range 2_000 {
		list := randomSlice(random, random.Intn(400), -1_000, 1_000)
		slices.Sort(list)
		lists = append(lists, list)
	}
	want := slices.Concat(lists...)
	slices.Sort(want)
	within(t, limit, func() {
		if got := trees.MergeSorted(lists); !slices.Equal(got, want) {
			t.Errorf("MergeSorted gave %d values, want %d in ascending order", len(got), len(want))
		}
	})
	check(t, "the merge of nothing", len(trees.MergeSorted(nil)), 0)
}
