package dynarray_test

import (
	"math/rand"
	"slices"
	"testing"
	"time"

	"dojo/dynarray"
)

func filled(count int) *dynarray.Array[int] {
	list := dynarray.New[int]()
	for i := range count {
		list.Add(i)
	}
	return list
}

func wantCap(t *testing.T, list *dynarray.Array[int], want int) {
	t.Helper()
	if list.Cap() != want {
		t.Errorf("Cap() = %d with %d elements, want %d", list.Cap(), list.Len(), want)
	}
}

func TestRandomOperationsMatchASlice(t *testing.T) {
	random := rand.New(rand.NewSource(7))
	var expected []int
	actual := dynarray.New[int]()
	for step := range 20_000 {
		op := random.Intn(6)
		i := random.Intn(max(len(expected), 1))
		got, want := 0, 0
		switch {
		case op <= 1 || len(expected) == 0:
			expected = append(expected, step)
			actual.Add(step)
		case op == 2:
			expected = slices.Insert(expected, i, step)
			actual.Insert(i, step)
		case op == 3:
			got, want = actual.Remove(i), expected[i]
			expected = slices.Delete(expected, i, i+1)
		case op == 4:
			got, _ = actual.RemoveLast()
			want = expected[len(expected)-1]
			expected = expected[:len(expected)-1]
		default:
			got, want = actual.Set(i, -step), expected[i]
			expected[i] = -step
		}
		if got != want || actual.Len() != len(expected) {
			t.Fatalf("step %d: got %d, want %d; %d elements, want %d", step, got, want, actual.Len(), len(expected))
		}
	}
	if got := slices.Collect(actual.All()); !slices.Equal(got, expected) {
		t.Errorf("the contents are %v, want %v", got, expected)
	}
	for i, want := range expected {
		if actual.At(i) != want {
			t.Errorf("At(%d) = %d, want %d", i, actual.At(i), want)
		}
	}
}

func TestBadIndexesPanic(t *testing.T) {
	list := dynarray.New[string]()
	if value, ok := list.RemoveLast(); ok {
		t.Errorf("RemoveLast on an empty array gave %q", value)
	}
	list.Insert(0, "a")
	for name, call := range map[string]func(){
		"At(1)":      func() { list.At(1) },
		"At(-1)":     func() { list.At(-1) },
		"Set(1)":     func() { list.Set(1, "b") },
		"Remove(1)":  func() { list.Remove(1) },
		"Insert(2)":  func() { list.Insert(2, "b") },
		"Insert(-1)": func() { list.Insert(-1, "b") },
	} {
		func() {
			defer func() {
				if recover() == nil {
					t.Errorf("%s did not panic", name)
				}
			}()
			call()
		}()
	}
	if got := slices.Collect(list.All()); !slices.Equal(got, []string{"a"}) {
		t.Errorf("the contents are %q", got)
	}
}

func TestARangeLoopCanStopEarly(t *testing.T) {
	for value := range filled(10).All() {
		if value == 3 {
			break
		}
	}
}

func TestTheCapacityGrowsGeometrically(t *testing.T) {
	list := dynarray.New[int]()
	changes, last := 0, list.Cap()
	for i := range 1_000_000 {
		list.Add(i)
		if list.Cap() != last {
			changes++
			last = list.Cap()
		}
	}
	if changes != 18 {
		t.Errorf("the capacity changed %d times, want 18", changes)
	}
	wantCap(t, list, 1<<20)
}

func TestShrinksExactlyAtAQuarterAndNeverBelowFour(t *testing.T) {
	list := filled(64)
	wantCap(t, list, 64)
	for list.Len() > 17 {
		list.RemoveLast()
	}
	wantCap(t, list, 64)
	list.RemoveLast()
	wantCap(t, list, 32)
	for list.Len() > 0 {
		list.Remove(0)
	}
	wantCap(t, list, 4)
}

func TestAddingAndRemovingAtABoundaryDoesNotThrash(t *testing.T) {
	list := filled(1024)
	changes, last := 0, list.Cap()
	for i := range 100_000 {
		list.Add(i)
		list.RemoveLast()
		if list.Cap() != last {
			changes++
			last = list.Cap()
		}
	}
	if changes > 2 {
		t.Errorf("the capacity changed %d times", changes)
	}
}

func TestMillionsOfAppendsAndRemovalsAreFast(t *testing.T) {
	within(t, 4*time.Second, func() {
		list := filled(3_000_000)
		for range 3_000_000 {
			list.RemoveLast()
		}
		if list.Len() != 0 {
			t.Errorf("%d elements are left", list.Len())
		}
	})
}
