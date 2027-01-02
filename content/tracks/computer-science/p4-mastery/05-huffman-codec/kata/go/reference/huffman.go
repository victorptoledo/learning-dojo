// Package huffman compresses bytes with canonical Huffman codes. See README.md.
package huffman

import (
	"cmp"
	"encoding/binary"
	"errors"
	"fmt"
	"maps"
	"math"
	"slices"
)

// ErrCorrupt reports data that Decode cannot read.
var ErrCorrupt = errors.New("huffman: corrupt data")

// Frequencies counts how many times each byte occurs.
func Frequencies(data []byte) map[byte]int {
	counts := map[byte]int{}
	for _, b := range data {
		counts[b]++
	}
	return counts
}

// Entropy returns the Shannon entropy of data in bits per byte.
func Entropy(data []byte) float64 {
	bits := 0.0
	for _, count := range Frequencies(data) {
		p := float64(count) / float64(len(data))
		bits -= p * math.Log2(p)
	}
	return bits
}

// CodeLengths returns the length of each symbol's code in an optimal prefix code.
func CodeLengths(frequencies map[byte]int) map[byte]int {
	type subtree struct {
		weight  int
		symbols []byte
	}
	lengths := map[byte]int{}
	var trees []subtree
	for symbol, count := range frequencies {
		lengths[symbol] = 0
		trees = append(trees, subtree{count, []byte{symbol}})
	}
	if len(trees) == 1 {
		lengths[trees[0].symbols[0]] = 1
	}
	for len(trees) > 1 {
		slices.SortFunc(trees, func(a, b subtree) int { return cmp.Compare(a.weight, b.weight) })
		merged := subtree{trees[0].weight + trees[1].weight, slices.Concat(trees[0].symbols, trees[1].symbols)}
		for _, symbol := range merged.symbols {
			lengths[symbol]++
		}
		trees = append(trees[2:], merged)
	}
	return lengths
}

// CanonicalCodes assigns the canonical code to each symbol, as a string of 0 and 1.
func CanonicalCodes(lengths map[byte]int) map[byte]string {
	symbols := slices.SortedFunc(maps.Keys(lengths), func(a, b byte) int {
		return cmp.Or(cmp.Compare(lengths[a], lengths[b]), cmp.Compare(a, b))
	})
	codes := make(map[byte]string, len(lengths))
	code, previous := 0, 0
	for _, symbol := range symbols {
		length := lengths[symbol]
		code <<= length - previous
		codes[symbol] = fmt.Sprintf("%0*b", length, code)
		code++
		previous = length
	}
	return codes
}

// Encode compresses data; empty data gives no bytes.
func Encode(data []byte) []byte {
	if len(data) == 0 {
		return nil
	}
	lengths := CodeLengths(Frequencies(data))
	codes := CanonicalCodes(lengths)
	out := []byte{byte(len(lengths) - 1)}
	for _, symbol := range slices.Sorted(maps.Keys(lengths)) {
		out = append(out, symbol, byte(lengths[symbol]))
	}
	out = binary.BigEndian.AppendUint32(out, uint32(len(data)))
	used := 0
	for _, symbol := range data {
		for _, bit := range codes[symbol] {
			if used%8 == 0 {
				out = append(out, 0)
			}
			if bit == '1' {
				out[len(out)-1] |= 0x80 >> (used % 8)
			}
			used++
		}
	}
	return out
}

// Decode restores the data that Encode compressed.
func Decode(blob []byte) ([]byte, error) {
	if len(blob) == 0 {
		return nil, nil
	}
	header := 1 + 2*(int(blob[0])+1)
	if len(blob) < header+4 {
		return nil, fmt.Errorf("%w: truncated header", ErrCorrupt)
	}
	lengths, err := readTable(blob[1:header])
	if err != nil {
		return nil, err
	}
	size := binary.BigEndian.Uint32(blob[header:])
	// turn the table around: from the bits of a code to its symbol
	symbols := map[string]byte{}
	for symbol, code := range CanonicalCodes(lengths) {
		symbols[code] = symbol
	}
	var out, bits []byte
	for _, b := range blob[header+4:] {
		for shift := 7; shift >= 0; shift-- {
			bits = append(bits, '0'+b>>shift&1)
			symbol, found := symbols[string(bits)]
			if !found {
				continue
			}
			out = append(out, symbol)
			bits = bits[:0]
			if uint32(len(out)) == size {
				return out, nil // what is left is padding
			}
		}
	}
	return nil, fmt.Errorf("%w: truncated data", ErrCorrupt)
}

func readTable(table []byte) (map[byte]int, error) {
	lengths := map[byte]int{}
	for entry := range slices.Chunk(table, 2) {
		if entry[1] == 0 || lengths[entry[0]] != 0 {
			return nil, fmt.Errorf("%w: bad code table", ErrCorrupt)
		}
		lengths[entry[0]] = int(entry[1])
	}
	return lengths, nil
}
