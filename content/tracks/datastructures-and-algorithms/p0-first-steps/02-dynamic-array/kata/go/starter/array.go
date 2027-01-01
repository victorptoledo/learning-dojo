package dynarray

import (
	"iter"
)

// Array is a growable array over a block of slots: it doubles when full and halves at a quarter
// full.
type Array[T any] struct{}

// New returns an empty array of capacity 4.
func New[T any]() *Array[T] {
	panic("todo new")
}

// Len is the number of elements.
func (a *Array[T]) Len() int {
	panic("todo len")
}

// Cap is the number of slots, used or not.
func (a *Array[T]) Cap() int {
	panic("todo cap")
}

// All visits the elements from index 0.
func (a *Array[T]) All() iter.Seq[T] {
	panic("todo all")
}

// At returns the element at index, and panics when there is none.
func (a *Array[T]) At(index int) T {
	panic("todo at")
}

// Set replaces the element at index and returns the old value.
func (a *Array[T]) Set(index int, value T) T {
	panic("todo set")
}

// Add adds a value at the end.
func (a *Array[T]) Add(value T) {
	panic("todo add")
}

// Insert adds a value before the element at index, and shifts the rest right.
func (a *Array[T]) Insert(index int, value T) {
	panic("todo insert")
}

// Remove removes and returns the element at index, and shifts the rest left.
func (a *Array[T]) Remove(index int) T {
	panic("todo remove")
}

// RemoveLast removes and returns the last element; ok is false when the array is empty.
func (a *Array[T]) RemoveLast() (value T, ok bool) {
	panic("todo remove last")
}
