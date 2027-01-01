package huffman

import (
	"cmp"
	"container/heap"
	"errors"
	"fmt"
	"slices"
)

const (
	// Symbols is the number of byte values.
	Symbols = 256
	// MaxLength is the longest code that is allowed.
	MaxLength = 62
)

// Archive holds the code length of each byte value, the number of bits written and the packed bits.
type Archive struct {
	Lengths  [Symbols]int
	BitCount int
	Bits     []byte
}

// CodeLengths gives the Huffman code length of each byte value, 0 for the unused ones.
func CodeLengths(frequencies [Symbols]int) ([Symbols]int, error) {
	var lengths [Symbols]int
	trees := &treeHeap{}
	for symbol, weight := range frequencies {
		if weight < 0 {
			return lengths, fmt.Errorf("negative frequency for byte %d", symbol)
		}
		if weight > 0 {
			*trees = append(*trees, tree{weight, symbol, []int{symbol}})
		}
	}
	if trees.Len() == 1 {
		lengths[(*trees)[0].smallest] = 1
	}
	heap.Init(trees)
	for trees.Len() > 1 {
		a, b := heap.Pop(trees).(tree), heap.Pop(trees).(tree)
		merged := slices.Concat(a.symbols, b.symbols)
		for _, symbol := range merged {
			lengths[symbol]++
		}
		heap.Push(trees, tree{a.weight + b.weight, min(a.smallest, b.smallest), merged})
	}
	return lengths, nil
}

// CanonicalCodes gives the canonical code of each byte value, 0 for the unused ones.
func CanonicalCodes(lengths [Symbols]int) ([Symbols]uint64, error) {
	var codes [Symbols]uint64
	for symbol, length := range lengths {
		if length < 0 || length > MaxLength {
			return codes, fmt.Errorf("bad length %d for byte %d", length, symbol)
		}
	}
	code, previous := uint64(0), 0
	for _, symbol := range sortedSymbols(lengths) {
		length := lengths[symbol]
		code <<= length - previous
		if code>>length != 0 {
			return codes, errors.New("the lengths do not fit in a prefix code")
		}
		codes[symbol] = code
		code++
		previous = length
	}
	return codes, nil
}

// Encode compresses bytes into an archive.
func Encode(data []byte) Archive {
	var frequencies [Symbols]int
	for _, symbol := range data {
		frequencies[symbol]++
	}
	// a code longer than MaxLength needs more data than any memory holds
	lengths, err := CodeLengths(frequencies)
	if err != nil {
		panic(err)
	}
	codes, err := CanonicalCodes(lengths)
	if err != nil {
		panic(err)
	}
	bitCount := 0
	for symbol, frequency := range frequencies {
		bitCount += frequency * lengths[symbol]
	}
	bits := make([]byte, 0, (bitCount+7)/8)
	pending, count := uint64(0), 0 // the last bits, which do not fill a byte yet
	for _, symbol := range data {
		for left := lengths[symbol]; left > 0; {
			take := min(left, 32) // in pieces, so that the pending bits fit
			left -= take
			pending = pending<<take | codes[symbol]>>left&(1<<take-1)
			count += take
			for count >= 8 {
				count -= 8
				bits = append(bits, byte(pending>>count))
			}
		}
	}
	if count > 0 {
		bits = append(bits, byte(pending<<(8-count)))
	}
	return Archive{lengths, bitCount, bits}
}

// Decode restores the bytes of an archive; a damaged archive is an error.
func Decode(archive Archive) ([]byte, error) {
	if _, err := CanonicalCodes(archive.Lengths); err != nil {
		return nil, err
	}
	if archive.BitCount < 0 || archive.BitCount > 8*len(archive.Bits) {
		return nil, fmt.Errorf("%d bits in %d bytes", archive.BitCount, len(archive.Bits))
	}
	// per length: the first canonical code, and the symbols of this length in order
	longest := slices.Max(archive.Lengths[:])
	first := make([]uint64, longest+1)
	symbols := make([][]byte, longest+1)
	for _, symbol := range sortedSymbols(archive.Lengths) {
		length := archive.Lengths[symbol]
		symbols[length] = append(symbols[length], byte(symbol))
	}
	for i := 1; i <= longest; i++ {
		first[i] = (first[i-1] + uint64(len(symbols[i-1]))) * 2
	}
	// ... then, for each bit:
	var data []byte
	code, length := uint64(0), 0
	for i := range archive.BitCount {
		length++
		if length > longest {
			return nil, errors.New("bits that match no code")
		}
		code = code<<1 | uint64(archive.Bits[i/8]>>(7-i%8)&1)
		if index := code - first[length]; index < uint64(len(symbols[length])) {
			data = append(data, symbols[length][index])
			code, length = 0, 0
		}
	}
	if length > 0 {
		return nil, errors.New("the bits end in the middle of a code")
	}
	return data, nil
}

// sortedSymbols returns the byte values that are used, by code length and then by value.
func sortedSymbols(lengths [Symbols]int) []int {
	var used []int
	for symbol, length := range lengths {
		if length > 0 {
			used = append(used, symbol)
		}
	}
	slices.SortStableFunc(used, func(a, b int) int { return lengths[a] - lengths[b] })
	return used
}

type tree struct {
	weight, smallest int
	symbols          []int
}

// treeHeap is a heap.Interface with the lightest tree first, ties by smallest symbol.
type treeHeap []tree

func (h treeHeap) Len() int { return len(h) }
func (h treeHeap) Less(i, j int) bool {
	return cmp.Or(cmp.Compare(h[i].weight, h[j].weight), h[i].smallest-h[j].smallest) < 0
}
func (h treeHeap) Swap(i, j int) { h[i], h[j] = h[j], h[i] }
func (h *treeHeap) Push(t any)   { *h = append(*h, t.(tree)) }

func (h *treeHeap) Pop() any {
	last := (*h)[len(*h)-1]
	*h = (*h)[:len(*h)-1]
	return last
}
