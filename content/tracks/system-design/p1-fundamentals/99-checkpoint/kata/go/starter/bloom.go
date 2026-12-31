package sharded

import (
	"math"
)

// BloomFilter is a set with false positives and no false negatives (the Bloom Filter kata, solved).
type BloomFilter struct {
	words  []uint64
	size   uint64
	hashes int
}

// ForCapacity sizes a filter for this many items at this false-positive rate.
func ForCapacity(expectedItems int, falsePositiveRate float64) *BloomFilter {
	n := float64(expectedItems)
	m := math.Ceil(-n * math.Log(falsePositiveRate) / (math.Ln2 * math.Ln2))
	return &BloomFilter{
		words:  make([]uint64, int(m)/64+1),
		size:   uint64(m),
		hashes: max(1, int(math.Round(m/n*math.Ln2))),
	}
}

// Add records the item.
func (f *BloomFilter) Add(item string) {
	h1, h2 := Hash128(item)
	for i := range f.hashes {
		p := (h1 + uint64(i)*h2) % f.size
		f.words[p/64] |= 1 << (p % 64)
	}
}

// MightContain is false when the item was never added.
func (f *BloomFilter) MightContain(item string) bool {
	h1, h2 := Hash128(item)
	for i := range f.hashes {
		if p := (h1 + uint64(i)*h2) % f.size; f.words[p/64]&(1<<(p%64)) == 0 {
			return false
		}
	}
	return true
}
