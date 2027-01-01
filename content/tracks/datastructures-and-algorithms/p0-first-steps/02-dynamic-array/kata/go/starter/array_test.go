package dynarray_test

import (
	"testing"

	"dojo/dynarray"
)

func TestAppendsAndReadsBack(t *testing.T) {
	list := dynarray.New[string]()
	list.Add("a")
	list.Add("b")
	if list.Len() != 2 || list.At(1) != "b" {
		t.Errorf("Len() = %d, At(1) = %q", list.Len(), list.At(1))
	}
}

func TestDoublesWhenFull(t *testing.T) {
	list := dynarray.New[int]()
	if list.Cap() != 4 {
		t.Errorf("a new array has capacity %d, want 4", list.Cap())
	}
	for i := range 5 {
		list.Add(i)
	}
	if list.Cap() != 8 {
		t.Errorf("Cap() = %d after 5 appends, want 8", list.Cap())
	}
}
