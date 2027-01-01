package logindex

import (
	"cmp"
	"errors"
	"fmt"
	"strings"
)

// watch counts one pattern, overlapping matches included.
type watch struct {
	pattern string
	pi      []int // the prefix function of the pattern
	counts  *counts
}

func newWatch(pattern string) *watch {
	w := &watch{pattern: pattern, pi: make([]int, len(pattern))}
	k := 0
	for i := 1; i < len(pattern); i++ {
		for k > 0 && pattern[i] != pattern[k] {
			k = w.pi[k-1]
		}
		if pattern[i] == pattern[k] {
			k++
		}
		w.pi[i] = k
	}
	return w
}

// matches counts the pattern in a line with KMP.
func (w *watch) matches(line string) int {
	found, k := 0, 0
	for i := range len(line) {
		for k > 0 && line[i] != w.pattern[k] {
			k = w.pi[k-1]
		}
		if line[i] == w.pattern[k] {
			k++
		}
		if k == len(w.pattern) {
			found++
			k = w.pi[k-1]
		}
	}
	return found
}

// Index is an editable log that answers range questions about the patterns it watches.
type Index struct {
	lines    []string
	capacity int
	watches  map[string]*watch
}

// New returns an empty log that watches no pattern.
func New() *Index {
	return &Index{capacity: 16, watches: map[string]*watch{}}
}

// Watch starts counting a pattern, in the lines already there too.
func (x *Index) Watch(pattern string) error {
	if pattern == "" {
		return errors.New("empty pattern")
	}
	if x.watches[pattern] != nil {
		return nil
	}
	w := newWatch(pattern)
	values := make([]int, len(x.lines))
	for i, line := range x.lines {
		values[i] = w.matches(line)
	}
	w.counts = newCounts(values, x.capacity)
	x.watches[pattern] = w
	return nil
}

// Append adds a line at the end and returns its number, counting from 0.
func (x *Index) Append(line string) (int, error) {
	if err := checkLine(line); err != nil {
		return 0, err
	}
	number := len(x.lines)
	if number == x.capacity {
		x.capacity *= 2
		for _, w := range x.watches {
			w.counts = newCounts(w.counts.values, x.capacity)
		}
	}
	x.lines = append(x.lines, line)
	x.recount(number)
	return number, nil
}

// Replace replaces the text of a line.
func (x *Index) Replace(number int, line string) error {
	if err := cmp.Or(x.checkNumber(number), checkLine(line)); err != nil {
		return err
	}
	x.lines[number] = line
	x.recount(number)
	return nil
}

// Len is the number of lines.
func (x *Index) Len() int {
	return len(x.lines)
}

// Line is the text of a line.
func (x *Index) Line(number int) (string, error) {
	if err := x.checkNumber(number); err != nil {
		return "", err
	}
	return x.lines[number], nil
}

// Count is the number of occurrences of a watched pattern in the lines [from, to).
func (x *Index) Count(pattern string, from, to int) (int, error) {
	w, err := x.ask(pattern, from, to)
	if err != nil {
		return 0, err
	}
	return w.counts.prefix(to) - w.counts.prefix(from), nil
}

// FirstLineWith is the first line at or after from that contains the pattern, or -1.
func (x *Index) FirstLineWith(pattern string, from int) (int, error) {
	w, err := x.ask(pattern, from, len(x.lines))
	if err != nil {
		return 0, err
	}
	line := w.counts.reaching(w.counts.prefix(from) + 1)
	if line >= len(x.lines) {
		return -1, nil
	}
	return line, nil
}

// BusiestLine is the line of [from, to) with the most occurrences, the first one on ties.
func (x *Index) BusiestLine(pattern string, from, to int) (int, error) {
	w, err := x.ask(pattern, from, to)
	if err != nil {
		return 0, err
	}
	if from == to {
		return 0, errors.New("empty range")
	}
	return w.counts.argMax(from, to), nil
}

// ask checks the input of a question and finds what is known about its pattern.
func (x *Index) ask(pattern string, from, to int) (*watch, error) {
	w := x.watches[pattern]
	if w == nil {
		return nil, fmt.Errorf("not watched: %q", pattern)
	}
	if from < 0 || from > to || to > len(x.lines) {
		return nil, fmt.Errorf("bad range [%d, %d) in a log of %d lines", from, to, len(x.lines))
	}
	return w, nil
}

func (x *Index) recount(number int) {
	for _, w := range x.watches {
		w.counts.set(number, w.matches(x.lines[number]))
	}
}

func (x *Index) checkNumber(number int) error {
	if number < 0 || number >= len(x.lines) {
		return fmt.Errorf("no line %d in a log of %d lines", number, len(x.lines))
	}
	return nil
}

func checkLine(line string) error {
	if strings.Contains(line, "\n") {
		return errors.New("a line cannot contain a line break")
	}
	return nil
}
