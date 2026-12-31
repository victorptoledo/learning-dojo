package bloom

import (
	"errors"
	"fmt"
	"math"
	"math/bits"
)

// BloomFilter has no false negatives and a tunable rate of false positives.
type BloomFilter struct {
	words  []uint64
	size   int
	hashes int
	added  int
}

// NewBloomFilter returns an empty filter of this many bits and hash functions.
func NewBloomFilter(size, hashes int) (*BloomFilter, error) {
	if size < 1 || hashes < 1 {
		return nil, errors.New("a filter needs at least one bit and one hash")
	}
	return &BloomFilter{words: make([]uint64, (size+63)/64), size: size, hashes: hashes}, nil
}

// ForCapacity sizes a filter for this many items at this false-positive rate.
func ForCapacity(expectedItems int64, falsePositiveRate float64) (*BloomFilter, error) {
	if expectedItems < 1 {
		return nil, errors.New("expect at least one item")
	}
	if !(falsePositiveRate > 0 && falsePositiveRate < 1) {
		return nil, errors.New("the false-positive rate must be between 0 and 1")
	}
	n := float64(expectedItems)
	m := math.Ceil(-n * math.Log(falsePositiveRate) / (math.Ln2 * math.Ln2))
	if m > math.MaxInt32 {
		return nil, fmt.Errorf("too many bits for one filter: %.0f", m)
	}
	return NewBloomFilter(int(m), max(1, int(math.Round(m/n*math.Ln2))))
}

// Add sets the bits of the item.
func (f *BloomFilter) Add(item string) {
	for _, p := range f.positions(item) {
		f.words[p/64] |= 1 << (p % 64)
	}
	f.added++
}

// MightContain is false when the item was never added and true when it probably was.
func (f *BloomFilter) MightContain(item string) bool {
	for _, p := range f.positions(item) {
		if f.words[p/64]&(1<<(p%64)) == 0 {
			return false
		}
	}
	return true
}

// BitCount is the size of the filter, m.
func (f *BloomFilter) BitCount() int {
	return f.size
}

// HashCount is the number of hash functions, k.
func (f *BloomFilter) HashCount() int {
	return f.hashes
}

// BitsSet is how many bits are 1 now.
func (f *BloomFilter) BitsSet() int {
	ones := 0
	for _, word := range f.words {
		ones += bits.OnesCount64(word)
	}
	return ones
}

// ItemsAdded counts the calls to Add.
func (f *BloomFilter) ItemsAdded() int {
	return f.added
}

// ExpectedFalsePositiveRate is (1 - e^(-k n / m))^k for the items added so far.
func (f *BloomFilter) ExpectedFalsePositiveRate() float64 {
	k := float64(f.hashes)
	return math.Pow(1-math.Exp(-k*float64(f.added)/float64(f.size)), k)
}

func (f *BloomFilter) positions(item string) []uint64 {
	h1, h2 := Hash128(item)
	result := make([]uint64, f.hashes)
	for i := range result {
		result[i] = (h1 + uint64(i)*h2) % uint64(f.size)
	}
	return result
}
