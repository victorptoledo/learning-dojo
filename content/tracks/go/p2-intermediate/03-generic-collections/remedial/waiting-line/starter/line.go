// Package line has a generic queue and helpers for ordered values and iterators.
package line

import (
	"cmp"
	"iter"
)

// Line is a first in, first out queue. Its zero value is empty and ready to use.
type Line[T any] struct {
	items []T
}

// Join adds items at the end.
func (l *Line[T]) Join(items ...T) {
	panic("todo: write Join")
}

// Next removes and returns the first item.
func (l *Line[T]) Next() (T, bool) {
	panic("todo: write Next")
}

// Len returns how many items wait.
func (l *Line[T]) Len() int {
	panic("todo: write Len")
}

// All yields each position and item, without removing them.
func (l *Line[T]) All() iter.Seq2[int, T] {
	panic("todo: write All")
}

// Longest returns the largest item.
func Longest[T cmp.Ordered](items ...T) (T, bool) {
	panic("todo: write Longest")
}

// Until yields the values of seq before the first one that stop accepts.
func Until[T any](seq iter.Seq[T], stop func(T) bool) iter.Seq[T] {
	panic("todo: write Until")
}
