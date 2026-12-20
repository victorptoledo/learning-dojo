package sheet

import (
	"errors"
	"iter"
)

// Range is a rectangle of cells such as A1:C2.
type Range struct{}

// ParseRange reads a range such as A1:C2.
func ParseRange(text string) (Range, error) {
	return Range{}, errors.New("todo")
}

// All yields the names of the cells row by row. todo: compute each one as it goes.
func (r Range) All() iter.Seq[string] {
	return func(yield func(string) bool) {}
}
