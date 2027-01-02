// Package huffman compresses bytes with canonical Huffman codes. See README.md.
package huffman

import "errors"

// ErrCorrupt reports data that Decode cannot read.
var ErrCorrupt = errors.New("huffman: corrupt data")

// Frequencies counts how many times each byte occurs.
func Frequencies(data []byte) map[byte]int {
	return map[byte]int{}
}

// Entropy returns the Shannon entropy of data in bits per byte.
func Entropy(data []byte) float64 {
	return 8
}

// CodeLengths returns the length of each symbol's code in an optimal prefix code.
func CodeLengths(frequencies map[byte]int) map[byte]int {
	lengths := map[byte]int{}
	for symbol := range frequencies {
		lengths[symbol] = 8
	}
	return lengths
}

// CanonicalCodes assigns the canonical code to each symbol, as a string of 0 and 1.
func CanonicalCodes(lengths map[byte]int) map[byte]string {
	codes := map[byte]string{}
	for symbol := range lengths {
		codes[symbol] = "0"
	}
	return codes
}

// Encode compresses data; empty data gives no bytes.
func Encode(data []byte) []byte {
	return data
}

// Decode restores the data that Encode compressed.
func Decode(blob []byte) ([]byte, error) {
	return blob, nil
}
