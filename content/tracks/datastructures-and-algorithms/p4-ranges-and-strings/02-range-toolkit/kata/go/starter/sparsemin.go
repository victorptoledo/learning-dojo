package ranges

// SparseMin finds the minimum of a range of fixed values in O(1).
type SparseMin struct{}

// NewSparseMin returns a table over a copy of the values.
func NewSparseMin(values []int) *SparseMin {
	panic("todo new sparse min")
}

// Min is the minimum of [lo, hi), which cannot be empty.
func (s *SparseMin) Min(lo, hi int) int {
	panic("todo min")
}
