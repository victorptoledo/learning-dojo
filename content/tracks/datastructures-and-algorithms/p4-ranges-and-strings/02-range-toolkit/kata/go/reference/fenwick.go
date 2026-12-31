package ranges

import (
	"math/bits"
	"slices"
)

// Fenwick changes one value and sums a range in O(log n), and can search by prefix.
type Fenwick struct {
	values    []int
	tree      []int // 1-based
	negatives int
}

// NewFenwick returns a tree over a copy of the values.
func NewFenwick(values []int) *Fenwick {
	f := &Fenwick{values: slices.Clone(values), tree: make([]int, len(values)+1)}
	copy(f.tree[1:], values)
	for i := 1; i < len(f.tree); i++ {
		if parent := i + i&-i; parent < len(f.tree) {
			f.tree[parent] += f.tree[i]
		}
		if values[i-1] < 0 {
			f.negatives++
		}
	}
	return f
}

// Len is the number of values.
func (f *Fenwick) Len() int {
	return len(f.values)
}

// Get returns the value at the index.
func (f *Fenwick) Get(index int) int {
	return f.values[index]
}

// Set replaces the value at the index.
func (f *Fenwick) Set(index, value int) {
	old := f.values[index]
	if old < 0 {
		f.negatives--
	}
	if value < 0 {
		f.negatives++
	}
	f.values[index] = value
	for i := index + 1; i < len(f.tree); i += i & -i {
		f.tree[i] += value - old
	}
}

// Add adds the delta to the value at the index.
func (f *Fenwick) Add(index, delta int) {
	f.Set(index, f.Get(index)+delta)
}

// Sum is the sum of the values in [lo, hi).
func (f *Fenwick) Sum(lo, hi int) int {
	checkRange(lo, hi, f.Len())
	return f.prefix(hi) - f.prefix(lo)
}

// FirstReaching is the smallest p such that the values of [0, p] add up to the target, or -1.
func (f *Fenwick) FirstReaching(target int) int {
	if target < 1 {
		panic("ranges: the target must be positive")
	}
	if f.negatives > 0 {
		panic("ranges: a negative value breaks the search by prefix")
	}
	position := 0 // how many values are known to add up to less than the target
	for step := 1 << bits.Len(uint(f.Len())); step > 0; step /= 2 {
		if next := position + step; next <= f.Len() && f.tree[next] < target {
			position = next
			target -= f.tree[next]
		}
	}
	if position == f.Len() {
		return -1
	}
	return position
}

func (f *Fenwick) prefix(count int) int {
	total := 0
	for i := count; i > 0; i -= i & -i {
		total += f.tree[i]
	}
	return total
}
