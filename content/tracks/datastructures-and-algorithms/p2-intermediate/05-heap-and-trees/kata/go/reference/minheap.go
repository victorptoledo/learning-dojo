package trees

import (
	"slices"
)

// MinHeap is a binary min-heap stored in a slice.
type MinHeap[T any] struct {
	items   []T
	compare func(a, b T) int
}

// NewHeap returns an empty heap. The comparison is negative when a comes first.
func NewHeap[T any](compare func(a, b T) int) *MinHeap[T] {
	return &MinHeap[T]{compare: compare}
}

// Heapify returns a heap of all the items, built bottom-up in O(n).
func Heapify[T any](items []T, compare func(a, b T) int) *MinHeap[T] {
	h := &MinHeap[T]{items: slices.Clone(items), compare: compare}
	for i := len(items)/2 - 1; i >= 0; i-- {
		h.siftDown(i)
	}
	return h
}

// Len is the number of items.
func (h *MinHeap[T]) Len() int {
	return len(h.items)
}

// Add puts an item in the heap.
func (h *MinHeap[T]) Add(item T) {
	i := len(h.items)
	h.items = append(h.items, item)
	for i > 0 {
		parent := (i - 1) / 2
		if h.compare(item, h.items[parent]) >= 0 {
			break
		}
		h.items[i] = h.items[parent]
		i = parent
	}
	h.items[i] = item
}

// Peek returns the smallest item; ok is false when the heap is empty.
func (h *MinHeap[T]) Peek() (item T, ok bool) {
	if len(h.items) == 0 {
		return item, false
	}
	return h.items[0], true
}

// Poll removes and returns the smallest item; ok is false when the heap is empty.
func (h *MinHeap[T]) Poll() (item T, ok bool) {
	item, ok = h.Peek()
	if !ok {
		return item, false
	}
	last := len(h.items) - 1
	h.items[0] = h.items[last]
	clear(h.items[last:]) // do not keep the item alive
	h.items = h.items[:last]
	if last > 0 {
		h.siftDown(0)
	}
	return item, true
}

func (h *MinHeap[T]) siftDown(i int) {
	item := h.items[i]
	for {
		child := 2*i + 1
		if child >= len(h.items) {
			break
		}
		if child+1 < len(h.items) && h.compare(h.items[child+1], h.items[child]) < 0 {
			child++
		}
		if h.compare(h.items[child], item) >= 0 {
			break
		}
		h.items[i] = h.items[child]
		i = child
	}
	h.items[i] = item
}
