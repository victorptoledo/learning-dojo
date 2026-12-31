package line_test

import (
	"iter"
	"slices"
	"testing"

	"dojo/line"
)

// counting yields 0, 1, 2, ... forever and counts the values it gave.
func counting(pulled *int) iter.Seq[int] {
	return func(yield func(int) bool) {
		for n := 0; ; n++ {
			*pulled++
			if !yield(n) {
				return
			}
		}
	}
}

func TestAnEmptyLine(t *testing.T) {
	var numbers line.Line[int]
	if got, ok := numbers.Next(); got != 0 || ok {
		t.Errorf("Next() = %d, %v, want 0, false", got, ok)
	}
	if numbers.Len() != 0 {
		t.Errorf("Len() = %d, want 0", numbers.Len())
	}
	for range numbers.All() {
		t.Error("All() of an empty line yielded something")
	}
}

func TestJoinAndNextCanBeMixed(t *testing.T) {
	var numbers line.Line[int]
	numbers.Join(1, 2)
	numbers.Next()
	numbers.Join(3)
	var got []int
	for numbers.Len() > 0 {
		n, _ := numbers.Next()
		got = append(got, n)
	}
	if want := []int{2, 3}; !slices.Equal(got, want) {
		t.Errorf("got %v, want %v", got, want)
	}
}

func TestAllDoesNotRemove(t *testing.T) {
	var names line.Line[string]
	names.Join("skipped", "Ada", "Alan", "Grace")
	names.Next()
	var got []string
	for i, name := range names.All() {
		if i != len(got) {
			t.Errorf("position %d, want %d", i, len(got))
		}
		got = append(got, name)
	}
	if want := []string{"Ada", "Alan", "Grace"}; !slices.Equal(got, want) {
		t.Errorf("All() = %v, want %v", got, want)
	}
	if names.Len() != 3 {
		t.Errorf("Len() = %d after All(), want 3", names.Len())
	}
}

func TestAllStopsWithTheLoop(t *testing.T) {
	var numbers line.Line[int]
	numbers.Join(1, 2, 3)
	seen := 0
	for range numbers.All() {
		seen++
		break
	}
	if seen != 1 {
		t.Errorf("the loop ran %d times, want 1", seen)
	}
}

func TestLongestWorksOnOrderedTypes(t *testing.T) {
	type minutes int
	if got, ok := line.Longest(minutes(3), minutes(9), minutes(5)); got != 9 || !ok {
		t.Errorf("Longest = %d, %v, want 9, true", got, ok)
	}
	if got, _ := line.Longest(-2, -7); got != -2 {
		t.Errorf("Longest(-2, -7) = %d, want -2", got)
	}
	if got, ok := line.Longest[string](); got != "" || ok {
		t.Errorf("Longest() = %q, %v, want \"\", false", got, ok)
	}
}

func TestUntilIsLazy(t *testing.T) {
	pulled := 0
	seq := line.Until(counting(&pulled), func(n int) bool { return n == 3 })
	if pulled != 0 {
		t.Errorf("building the iterator pulled %d values", pulled)
	}
	if got, want := slices.Collect(seq), []int{0, 1, 2}; !slices.Equal(got, want) {
		t.Errorf("Until = %v, want %v", got, want)
	}
	if pulled != 4 {
		t.Errorf("pulled %d values, want 4", pulled)
	}
}

func TestUntilStopsWithTheLoop(t *testing.T) {
	pulled := 0
	for range line.Until(counting(&pulled), func(int) bool { return false }) {
		if pulled == 2 {
			break
		}
	}
	if pulled != 2 {
		t.Errorf("pulled %d values, want 2", pulled)
	}
}
