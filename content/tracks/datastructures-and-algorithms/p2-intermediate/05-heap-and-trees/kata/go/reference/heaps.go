package trees

import (
	"cmp"
)

// Largest returns the k largest values, largest first.
func Largest(values []int, k int) []int {
	if k <= 0 {
		return nil
	}
	h := NewHeap(cmp.Compare[int]) // the k largest so far
	for _, value := range values {
		if h.Len() < k {
			h.Add(value)
		} else if smallest, _ := h.Peek(); value > smallest { // it beats the smallest of the k
			h.Poll()
			h.Add(value)
		}
	}
	largest := make([]int, h.Len())
	for i := len(largest) - 1; i >= 0; i-- {
		largest[i], _ = h.Poll()
	}
	return largest
}

// MergeSorted merges sorted slices into one sorted slice.
func MergeSorted(lists [][]int) []int {
	// the heap holds what is left of each list, ordered by its first value
	h := NewHeap(func(a, b []int) int { return cmp.Compare(a[0], b[0]) })
	for _, list := range lists {
		if len(list) > 0 {
			h.Add(list)
		}
	}
	var merged []int
	for h.Len() > 0 {
		list, _ := h.Poll()
		merged = append(merged, list[0])
		if len(list) > 1 {
			h.Add(list[1:])
		}
	}
	return merged
}
