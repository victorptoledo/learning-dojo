package trees

// MinHeap is a binary min-heap stored in a slice.
type MinHeap[T any] struct{}

// NewHeap returns an empty heap. The comparison is negative when a comes first.
func NewHeap[T any](compare func(a, b T) int) *MinHeap[T] {
	panic("todo new heap")
}

// Heapify returns a heap of all the items, built bottom-up in O(n).
func Heapify[T any](items []T, compare func(a, b T) int) *MinHeap[T] {
	panic("todo heapify")
}

// Len is the number of items.
func (h *MinHeap[T]) Len() int {
	panic("todo len")
}

// Add puts an item in the heap.
func (h *MinHeap[T]) Add(item T) {
	panic("todo add")
}

// Peek returns the smallest item; ok is false when the heap is empty.
func (h *MinHeap[T]) Peek() (item T, ok bool) {
	panic("todo peek")
}

// Poll removes and returns the smallest item; ok is false when the heap is empty.
func (h *MinHeap[T]) Poll() (item T, ok bool) {
	panic("todo poll")
}
