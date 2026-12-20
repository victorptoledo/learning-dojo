package sheet

import (
	"fmt"
	"iter"
	"regexp"
	"strconv"
)

var rangeShape = regexp.MustCompile(`^([A-Z])([1-9][0-9]?):([A-Z])([1-9][0-9]?)$`)

// Range is a rectangle of cells such as A1:C2, walked row by row without building a list (Iterator).
type Range struct {
	firstColumn, lastColumn byte
	firstRow, lastRow       int
}

// ParseRange reads a range such as A1:C2.
func ParseRange(text string) (Range, error) {
	m := rangeShape.FindStringSubmatch(text)
	if m == nil {
		return Range{}, fmt.Errorf("not a range: %s", text)
	}
	r1, _ := strconv.Atoi(m[2])
	r2, _ := strconv.Atoi(m[4])
	r := Range{firstColumn: m[1][0], lastColumn: m[3][0], firstRow: r1, lastRow: r2}
	if r.firstColumn > r.lastColumn || r.firstRow > r.lastRow {
		return Range{}, fmt.Errorf("a range goes from its top-left to its bottom-right cell: %s", text)
	}
	return r, nil
}

// All yields the names of the cells row by row.
func (r Range) All() iter.Seq[string] {
	return func(yield func(string) bool) {
		for row := r.firstRow; row <= r.lastRow; row++ {
			for column := r.firstColumn; column <= r.lastColumn; column++ {
				if !yield(fmt.Sprintf("%c%d", column, row)) {
					return
				}
			}
		}
	}
}
