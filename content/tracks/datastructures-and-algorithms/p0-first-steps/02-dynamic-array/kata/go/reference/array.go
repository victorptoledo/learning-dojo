package dynarray

import (
	"fmt"
	"iter"
)

const minCapacity = 4

// Array is a growable array over a block of slots: it doubles when full and halves at a quarter
// full.
type Array[T any] struct {
	slots  []T // its length is the capacity
	length int
}

// New returns an empty array of capacity 4.
func New[T any]() *Array[T] {
	return &Array[T]{slots: make([]T, minCapacity)}
}

// Len is the number of elements.
func (a *Array[T]) Len() int {
	return a.length
}

// Cap is the number of slots, used or not.
func (a *Array[T]) Cap() int {
	return len(a.slots)
}

// All visits the elements from index 0.
func (a *Array[T]) All() iter.Seq[T] {
	return func(yield func(T) bool) {
		for i := range a.length {
			if !yield(a.slots[i]) {
				return
			}
		}
	}
}

// At returns the element at index, and panics when there is none.
func (a *Array[T]) At(index int) T {
	a.check(index, a.length)
	return a.slots[index]
}

// Set replaces the element at index and returns the old value.
func (a *Array[T]) Set(index int, value T) T {
	old := a.At(index)
	a.slots[index] = value
	return old
}

// Add adds a value at the end.
func (a *Array[T]) Add(value T) {
	a.Insert(a.length, value)
}

// Insert adds a value before the element at index, and shifts the rest right.
func (a *Array[T]) Insert(index int, value T) {
	a.check(index, a.length+1)
	if a.length == len(a.slots) {
		a.resize(2 * a.length)
	}
	copy(a.slots[index+1:], a.slots[index:a.length])
	a.slots[index] = value
	a.length++
}

// Remove removes and returns the element at index, and shifts the rest left.
func (a *Array[T]) Remove(index int) T {
	old := a.At(index)
	copy(a.slots[index:], a.slots[index+1:a.length])
	a.length--
	clear(a.slots[a.length : a.length+1]) // do not keep the old value alive
	if len(a.slots) > minCapacity && a.length <= len(a.slots)/4 {
		a.resize(len(a.slots) / 2)
	}
	return old
}

// RemoveLast removes and returns the last element; ok is false when the array is empty.
func (a *Array[T]) RemoveLast() (value T, ok bool) {
	if a.length == 0 {
		return value, false
	}
	return a.Remove(a.length - 1), true
}

func (a *Array[T]) resize(capacity int) {
	slots := make([]T, capacity)
	copy(slots, a.slots[:a.length])
	a.slots = slots
}

func (a *Array[T]) check(index, end int) {
	if index < 0 || index >= end {
		panic(fmt.Sprintf("dynarray: index %d is not in 0..%d", index, end-1))
	}
}
