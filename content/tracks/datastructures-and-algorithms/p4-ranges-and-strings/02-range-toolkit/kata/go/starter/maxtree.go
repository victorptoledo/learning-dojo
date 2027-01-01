package ranges

// MaxTree changes one value, and finds the maximum of a range and its first position, in
// O(log n).
type MaxTree struct{}

// NewMaxTree returns a tree over a copy of the values.
func NewMaxTree(values []int) *MaxTree {
	panic("todo new max tree")
}

// Set replaces the value at the index.
func (t *MaxTree) Set(index, value int) {
	panic("todo set")
}

// Max is the maximum of [lo, hi), which cannot be empty.
func (t *MaxTree) Max(lo, hi int) int {
	panic("todo max")
}

// ArgMax is the first position of the maximum of [lo, hi).
func (t *MaxTree) ArgMax(lo, hi int) int {
	panic("todo arg max")
}
