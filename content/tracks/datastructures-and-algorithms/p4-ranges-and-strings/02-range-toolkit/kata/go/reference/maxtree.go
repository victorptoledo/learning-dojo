package ranges

import (
	"slices"
)

// MaxTree changes one value, and finds the maximum of a range and its first position, in
// O(log n).
type MaxTree struct {
	values []int
	best   []int // the position of the maximum of each node
}

// NewMaxTree returns a tree over a copy of the values.
func NewMaxTree(values []int) *MaxTree {
	n := len(values)
	t := &MaxTree{slices.Clone(values), make([]int, 2*n)}
	for i := range n {
		t.best[n+i] = i
	}
	for node := n - 1; node > 0; node-- {
		t.update(node)
	}
	return t
}

// Set replaces the value at the index.
func (t *MaxTree) Set(index, value int) {
	t.values[index] = value
	for node := (index + len(t.values)) / 2; node > 0; node /= 2 {
		t.update(node)
	}
}

// Max is the maximum of [lo, hi), which cannot be empty.
func (t *MaxTree) Max(lo, hi int) int {
	return t.values[t.ArgMax(lo, hi)]
}

// ArgMax is the first position of the maximum of [lo, hi).
func (t *MaxTree) ArgMax(lo, hi int) int {
	n := len(t.values)
	checkRange(lo, hi, n)
	checkNotEmpty(lo, hi)
	best := lo
	for low, high := lo+n, hi+n; low < high; low, high = low/2, high/2 {
		if low%2 == 1 {
			best = t.better(best, t.best[low])
			low++
		}
		if high%2 == 1 {
			high--
			best = t.better(best, t.best[high])
		}
	}
	return best
}

func (t *MaxTree) update(node int) {
	t.best[node] = t.better(t.best[2*node], t.best[2*node+1])
}

func (t *MaxTree) better(a, b int) int {
	if t.values[a] > t.values[b] || t.values[a] == t.values[b] && a < b {
		return a
	}
	return b
}
