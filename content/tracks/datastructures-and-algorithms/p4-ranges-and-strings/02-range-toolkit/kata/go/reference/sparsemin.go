package ranges

import (
	"math/bits"
	"slices"
)

// SparseMin finds the minimum of a range of fixed values in O(1).
type SparseMin struct {
	table [][]int // table[k][i]: the minimum of the 2^k values from i
}

// NewSparseMin returns a table over a copy of the values.
func NewSparseMin(values []int) *SparseMin {
	level := slices.Clone(values)
	table := [][]int{level}
	for width := 1; 2*width <= len(values); width *= 2 {
		next := make([]int, len(level)-width)
		for i := range next {
			next[i] = min(level[i], level[i+width])
		}
		table = append(table, next)
		level = next
	}
	return &SparseMin{table}
}

// Min is the minimum of [lo, hi), which cannot be empty.
func (s *SparseMin) Min(lo, hi int) int {
	checkRange(lo, hi, len(s.table[0]))
	checkNotEmpty(lo, hi)
	k := bits.Len(uint(hi-lo)) - 1
	return min(s.table[k][lo], s.table[k][hi-1<<k])
}
