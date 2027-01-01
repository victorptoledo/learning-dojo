package ranges

// Fenwick changes one value and sums a range in O(log n), and can search by prefix.
type Fenwick struct{}

// NewFenwick returns a tree over a copy of the values.
func NewFenwick(values []int) *Fenwick {
	panic("todo new fenwick")
}

// Len is the number of values.
func (f *Fenwick) Len() int {
	panic("todo len")
}

// Get returns the value at the index.
func (f *Fenwick) Get(index int) int {
	panic("todo get")
}

// Set replaces the value at the index.
func (f *Fenwick) Set(index, value int) {
	panic("todo set")
}

// Add adds the delta to the value at the index.
func (f *Fenwick) Add(index, delta int) {
	panic("todo add")
}

// Sum is the sum of the values in [lo, hi).
func (f *Fenwick) Sum(lo, hi int) int {
	panic("todo sum")
}

// FirstReaching is the smallest p such that the values of [0, p] add up to the target, or -1.
func (f *Fenwick) FirstReaching(target int) int {
	panic("todo first reaching")
}
