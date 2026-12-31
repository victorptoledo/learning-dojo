package bloom_test

import (
	"fmt"
	"math"
	"testing"

	"dojo/bloom"
)

func must(t *testing.T) func(*bloom.BloomFilter, error) *bloom.BloomFilter {
	return func(filter *bloom.BloomFilter, err error) *bloom.BloomFilter {
		t.Helper()
		if err != nil {
			t.Fatalf("the filter was refused: %v", err)
		}
		return filter
	}
}

func filled(t *testing.T) *bloom.BloomFilter {
	t.Helper()
	filter := must(t)(bloom.ForCapacity(10_000, 0.01))
	for i := range 10_000 {
		filter.Add(fmt.Sprintf("in-%d", i))
	}
	return filter
}

func positions(item string) map[uint64]bool {
	h1, h2 := bloom.Hash128(item)
	return map[uint64]bool{h1 % 1000: true, (h1 + h2) % 1000: true, (h1 + 2*h2) % 1000: true}
}

func TestTheBitsSetAreTheDoubleHashingPositions(t *testing.T) {
	filter := must(t)(bloom.NewBloomFilter(1000, 3))
	filter.Add("x")
	set := positions("x")
	if filter.BitsSet() != len(set) || filter.ItemsAdded() != 1 {
		t.Errorf("BitsSet = %d, ItemsAdded = %d; want %d and 1", filter.BitsSet(), filter.ItemsAdded(), len(set))
	}
	if !filter.MightContain("x") {
		t.Error("x was added")
	}
	for i := range 3000 {
		probe := fmt.Sprintf("probe-%d", i)
		expected := true
		for p := range positions(probe) {
			expected = expected && set[p]
		}
		if filter.MightContain(probe) != expected {
			t.Fatalf("MightContain(%q) = %v", probe, !expected)
		}
	}
}

func TestThereAreNoFalseNegatives(t *testing.T) {
	filter := filled(t)
	for i := range 10_000 {
		if !filter.MightContain(fmt.Sprintf("in-%d", i)) {
			t.Fatalf("in-%d was added", i)
		}
	}
}

func TestTheFalsePositiveRateStaysCloseToTheTarget(t *testing.T) {
	filter := filled(t)
	falsePositives := 0
	for i := range 100_000 {
		if filter.MightContain(fmt.Sprintf("out-%d", i)) {
			falsePositives++
		}
	}
	rate := float64(falsePositives) / 100_000
	if rate >= 0.02 {
		t.Errorf("false-positive rate %v", rate)
	}
	if rate <= 0.002 {
		t.Errorf("a rate of %v means the filter is far bigger or uses other positions", rate)
	}
}

func TestCapacitySizingFollowsTheFormulas(t *testing.T) {
	for _, tc := range []struct {
		items        int64
		rate         float64
		bits, hashes int
	}{{1000, 0.01, 9586, 7}, {1000, 0.001, 14378, 10}, {1, 0.5, 2, 1}} {
		filter := must(t)(bloom.ForCapacity(tc.items, tc.rate))
		if filter.BitCount() != tc.bits || filter.HashCount() != tc.hashes {
			t.Errorf("ForCapacity(%d, %v) has %d bits and %d hashes, want %d and %d",
				tc.items, tc.rate, filter.BitCount(), filter.HashCount(), tc.bits, tc.hashes)
		}
	}
}

func TestTheExpectedRateGrowsWithTheItems(t *testing.T) {
	filter := must(t)(bloom.ForCapacity(1000, 0.01))
	if rate := filter.ExpectedFalsePositiveRate(); rate != 0 {
		t.Errorf("an empty filter has rate 0, got %v", rate)
	}
	for i := range 1000 {
		filter.Add(fmt.Sprintf("item-%d", i))
	}
	if rate := filter.ExpectedFalsePositiveRate(); rate < 0.008 || rate > 0.012 {
		t.Errorf("expected about 1 %%, got %v", rate)
	}
	for i := range 2000 {
		filter.Add(fmt.Sprintf("more-%d", i))
	}
	if rate := filter.ExpectedFalsePositiveRate(); rate < 0.1 {
		t.Errorf("an overfilled filter degrades, got %v", rate)
	}
	if filter.ItemsAdded() != 3000 {
		t.Errorf("ItemsAdded = %d, want 3000", filter.ItemsAdded())
	}
}

func TestAddingTheSameItemAgainSetsNoNewBits(t *testing.T) {
	filter := must(t)(bloom.NewBloomFilter(4096, 5))
	filter.Add("same")
	ones := filter.BitsSet()
	filter.Add("same")
	if filter.BitsSet() != ones || filter.ItemsAdded() != 2 {
		t.Errorf("BitsSet went from %d to %d, ItemsAdded = %d", ones, filter.BitsSet(), filter.ItemsAdded())
	}
	if must(t)(bloom.NewBloomFilter(4096, 5)).MightContain("same") {
		t.Error("filters share no state")
	}
}

func TestTheArrayHoldsBitsNotBooleans(t *testing.T) {
	allocated := testing.Benchmark(func(b *testing.B) {
		b.ReportAllocs()
		for b.Loop() {
			_, _ = bloom.NewBloomFilter(8_000_000, 3)
		}
	}).AllocedBytesPerOp()
	if allocated > 1_200_000 {
		t.Errorf("a filter of 8,000,000 bits uses %d bytes: one million are enough", allocated)
	}
}

func TestImpossibleFiltersAreRefused(t *testing.T) {
	for _, args := range [][2]int{{0, 3}, {100, 0}} {
		if _, err := bloom.NewBloomFilter(args[0], args[1]); err == nil {
			t.Errorf("NewBloomFilter(%v) should be refused", args)
		}
	}
	for _, tc := range []struct {
		items int64
		rate  float64
	}{{0, 0.01}, {100, 0}, {100, 1}, {math.MaxInt64 / 4, 0.01}} {
		if _, err := bloom.ForCapacity(tc.items, tc.rate); err == nil {
			t.Errorf("ForCapacity(%d, %v) should be refused", tc.items, tc.rate)
		}
	}
}
