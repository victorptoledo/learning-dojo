package bloom_test

import (
	"testing"

	"dojo/bloom"
)

func TestAnAddedItemIsAlwaysFound(t *testing.T) {
	filter, err := bloom.NewBloomFilter(1024, 3)
	if err != nil {
		t.Fatal(err)
	}
	filter.Add("user:42")
	if !filter.MightContain("user:42") {
		t.Error("user:42 was added")
	}
}

func TestAnEmptyFilterContainsNothing(t *testing.T) {
	filter, err := bloom.NewBloomFilter(1024, 3)
	if err != nil {
		t.Fatal(err)
	}
	if filter.MightContain("user:42") {
		t.Error("nothing was added")
	}
}
