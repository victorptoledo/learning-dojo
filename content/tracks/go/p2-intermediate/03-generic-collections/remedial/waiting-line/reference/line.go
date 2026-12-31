// Package line has a generic queue and helpers for ordered values and iterators.
package line

import (
	"cmp"
	"iter"
	"slices"
)

// Line is a first in, first out queue. Its zero value is empty and ready to use.
type Line[T any] struct {
	items []T
}

// Join adds items at the end.
func (l *Line[T]) Join(items ...T) {
	l.items = append(l.items, items...)
}

// Next removes and returns the first item.
func (l *Line[T]) Next() (T, bool) {
	var zero T
	if len(l.items) == 0 {
		return zero, false
	}
	first := l.items[0]
	l.items[0] = zero // let the garbage collector free what the item points at
	l.items = l.items[1:]
	return first, true
}

// Len returns how many items wait.
func (l *Line[T]) Len() int {
	return len(l.items)
}

// All yields each position and item, without removing them.
func (l *Line[T]) All() iter.Seq2[int, T] {
	return slices.All(l.items)
}

// Longest returns the largest item.
func Longest[T cmp.Ordered](items ...T) (T, bool) {
	if len(items) == 0 {
		var zero T
		return zero, false
	}
	return slices.Max(items), true
}

// Until yields the values of seq before the first one that stop accepts.
func Until[T any](seq iter.Seq[T], stop func(T) bool) iter.Seq[T] {
	return func(yield func(T) bool) {
		for v := range seq {
			if stop(v) || !yield(v) {
				return
			}
		}
	}
}
