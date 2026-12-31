package huffman_test

import (
	"fmt"
	"reflect"
	"testing"

	"dojo/huffman"
)

// must turns (answer, error) into the answer, and panics on an error.
func must[T any](answer T, err error) T {
	if err != nil {
		panic(fmt.Sprintf("unexpected error: %v", err))
	}
	return answer
}

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func TestLengthsAndCanonicalCodes(t *testing.T) {
	lengths := must(huffman.CodeLengths([256]int{'a': 5, 'b': 2, 'c': 1, 'd': 1}))
	check(t, "CodeLengths", lengths, [256]int{'a': 1, 'b': 2, 'c': 3, 'd': 3})
	codes := must(huffman.CanonicalCodes(lengths))
	check(t, "CanonicalCodes", codes, [256]uint64{'a': 0b0, 'b': 0b10, 'c': 0b110, 'd': 0b111})
}

func TestBitsArePackedMostSignificantFirst(t *testing.T) {
	archive := huffman.Encode([]byte{0, 0, 1})
	check(t, "BitCount", archive.BitCount, 3)
	check(t, "Bits", archive.Bits, []byte{0b0010_0000})
}

func TestARoundTrip(t *testing.T) {
	text := "abracadabra, said the wizard 🧙"
	check(t, "Decode", string(must(huffman.Decode(huffman.Encode([]byte(text))))), text)
}
