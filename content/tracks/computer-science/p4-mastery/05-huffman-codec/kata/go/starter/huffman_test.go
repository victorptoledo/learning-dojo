package huffman_test

import (
	"maps"
	"testing"

	"dojo/huffman"
)

func TestFrequenciesCountsBytes(t *testing.T) {
	want := map[byte]int{'a': 2, 'b': 1, 'c': 1}
	if got := huffman.Frequencies([]byte("abca")); !maps.Equal(got, want) {
		t.Errorf("Frequencies(abca) = %v, want %v", got, want)
	}
}

func TestCanonicalCodesForThreeSymbols(t *testing.T) {
	want := map[byte]string{'a': "0", 'b': "10", 'c': "11"}
	if got := huffman.CanonicalCodes(map[byte]int{'a': 1, 'b': 2, 'c': 2}); !maps.Equal(got, want) {
		t.Errorf("CanonicalCodes() = %v, want %v", got, want)
	}
}

func TestRoundTrip(t *testing.T) {
	got, err := huffman.Decode(huffman.Encode([]byte("hello, huffman")))
	if err != nil || string(got) != "hello, huffman" {
		t.Errorf("round trip = %q, %v", got, err)
	}
}
