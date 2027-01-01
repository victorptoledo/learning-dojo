package hashmap_test

import (
	"fmt"
	"maps"
	"math/rand"
	"slices"
	"testing"
	"time"

	"dojo/hashmap"
)

func hashInt(key int) uint64 { return uint64(key) }

func TestRandomOperationsMatchAMap(t *testing.T) {
	random := rand.New(rand.NewSource(11))
	expected := map[string]int{}
	actual := hashmap.New[string, int](hashString)
	for step := range 50_000 {
		key := fmt.Sprint("k", random.Intn(5_000))
		want, wantFound := expected[key]
		var got int
		var found bool
		switch random.Intn(4) {
		case 0, 1:
			got, found = actual.Put(key, step)
			expected[key] = step
		case 2:
			got, found = actual.Delete(key)
			delete(expected, key)
		default:
			got, found = actual.Get(key)
			if actual.Has(key) != found {
				t.Fatalf("step %d: Has and Get disagree on %q", step, key)
			}
		}
		if got != want || found != wantFound || actual.Len() != len(expected) {
			t.Fatalf("step %d, key %q: got %d, %v with %d keys; want %d, %v with %d keys",
				step, key, got, found, actual.Len(), want, wantFound, len(expected))
		}
	}
	if got, want := slices.Sorted(slices.Values(actual.Keys())), slices.Sorted(maps.Keys(expected)); !slices.Equal(got, want) {
		t.Errorf("Keys() has %d keys, want the %d of the map", len(got), len(want))
	}
}

func TestZeroValuesAreKept(t *testing.T) {
	m := hashmap.New[string, int](hashString)
	m.Put("", 0)
	if value, found := m.Get(""); !found || value != 0 {
		t.Errorf("Get = %d, %v; want 0, true", value, found)
	}
	if _, found := m.Delete("other"); found || m.Has("other") || m.Len() != 1 {
		t.Error("a missing key was found")
	}
}

func TestCollidingHashesAreToldApartByEquality(t *testing.T) {
	m := hashmap.New[int, int](func(int) uint64 { return 42 })
	for i := range 2_000 {
		m.Put(i, i)
	}
	if m.Len() != 2_000 || m.LongestChain() != 2_000 {
		t.Errorf("%d keys, longest chain %d; every key shares one bucket", m.Len(), m.LongestChain())
	}
	for i := 0; i < 2_000; i += 7 {
		if got, _ := m.Get(i); got != i {
			t.Errorf("Get(%d) = %d", i, got)
		}
	}
	for _, i := range []int{10, 0, 1_999} { // in the middle and at both ends of the chain
		if got, found := m.Delete(i); got != i || !found || m.Has(i) {
			t.Errorf("Delete(%d) = %d, %v", i, got, found)
		}
	}
	if m.Len() != 1_997 {
		t.Errorf("Len() = %d, want 1997", m.Len())
	}
}

func TestTheTableDoublesAtALoadFactorOfThreeQuarters(t *testing.T) {
	m := hashmap.New[int, int](hashInt)
	want := func(buckets, length int) {
		t.Helper()
		if m.BucketCount() != buckets || m.Len() != length {
			t.Errorf("%d buckets for %d keys, want %d for %d", m.BucketCount(), m.Len(), buckets, length)
		}
	}
	for i := range 12 {
		m.Put(i, i)
	}
	want(16, 12) // exactly 0.75
	m.Put(12, 12)
	want(32, 13)
	m.Put(12, 13) // replacing does not add
	want(32, 13)
	for i := range 100_000 {
		m.Put(1_000+i, i)
		if m.Len()*4 > m.BucketCount()*3 {
			t.Fatalf("%d keys in %d buckets", m.Len(), m.BucketCount())
		}
	}
	want(262_144, 100_013)
}

func TestKeysThatDifferOnlyInHighBitsAreSpread(t *testing.T) {
	m := hashmap.New[int, int](hashInt)
	within(t, 4*time.Second, func() {
		for i := range 65_536 {
			m.Put(i<<16, i)
		}
		for i := range 65_536 {
			if got, _ := m.Get(i << 16); got != i {
				t.Errorf("Get(%d) = %d, want %d", i<<16, got, i)
			}
		}
	})
	if m.LongestChain() > 16 {
		t.Errorf("the longest chain has %d entries", m.LongestChain())
	}
}

func TestAMillionOperationsAreFast(t *testing.T) {
	within(t, 5*time.Second, func() {
		m := hashmap.New[int, int](hashInt)
		for i := range 1_000_000 {
			m.Put(i*31, i)
		}
		sum := 0
		for i := range 1_000_000 {
			value, _ := m.Get(i * 31)
			sum += value
		}
		if sum != 499_999_500_000 {
			t.Errorf("the values sum to %d", sum)
		}
	})
}
