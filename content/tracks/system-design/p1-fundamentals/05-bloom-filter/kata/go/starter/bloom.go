package bloom

// BloomFilter has no false negatives and a tunable rate of false positives.
type BloomFilter struct{}

// NewBloomFilter returns an empty filter of this many bits and hash functions.
func NewBloomFilter(size, hashes int) (*BloomFilter, error) {
	panic("todo filter")
}

// ForCapacity sizes a filter for this many items at this false-positive rate.
func ForCapacity(expectedItems int64, falsePositiveRate float64) (*BloomFilter, error) {
	panic("todo size for a capacity")
}

// Add sets the bits of the item.
func (f *BloomFilter) Add(item string) {
	panic("todo add")
}

// MightContain is false when the item was never added and true when it probably was.
func (f *BloomFilter) MightContain(item string) bool {
	panic("todo might contain")
}

// BitCount is the size of the filter, m.
func (f *BloomFilter) BitCount() int {
	panic("todo bit count")
}

// HashCount is the number of hash functions, k.
func (f *BloomFilter) HashCount() int {
	panic("todo hash count")
}

// BitsSet is how many bits are 1 now.
func (f *BloomFilter) BitsSet() int {
	panic("todo bits set")
}

// ItemsAdded counts the calls to Add.
func (f *BloomFilter) ItemsAdded() int {
	panic("todo items added")
}

// ExpectedFalsePositiveRate is (1 - e^(-k n / m))^k for the items added so far.
func (f *BloomFilter) ExpectedFalsePositiveRate() float64 {
	panic("todo expected rate")
}
