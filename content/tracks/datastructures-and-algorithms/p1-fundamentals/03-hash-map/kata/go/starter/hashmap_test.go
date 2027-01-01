package hashmap_test

import (
	"testing"

	"dojo/hashmap"
)

// hashString is the hash of a string for these tests (FNV-1a).
func hashString(text string) uint64 {
	h := uint64(14695981039346656037)
	for i := range len(text) {
		h = (h ^ uint64(text[i])) * 1099511628211
	}
	return h
}

func TestPutGetAndReplace(t *testing.T) {
	ages := hashmap.New[string, int](hashString)
	if old, replaced := ages.Put("ada", 36); replaced {
		t.Errorf("the first Put replaced %d", old)
	}
	if old, replaced := ages.Put("ada", 37); !replaced || old != 36 {
		t.Errorf("the second Put = %d, %v; want 36, true", old, replaced)
	}
	if age, found := ages.Get("ada"); !found || age != 37 {
		t.Errorf("Get = %d, %v; want 37, true", age, found)
	}
	if ages.Len() != 1 {
		t.Errorf("Len() = %d, want 1", ages.Len())
	}
}

func TestANewMapHasSixteenBuckets(t *testing.T) {
	if got := hashmap.New[string, string](hashString).BucketCount(); got != 16 {
		t.Errorf("BucketCount() = %d, want 16", got)
	}
}
