package huffman_test

import (
	"bytes"
	"cmp"
	"fmt"
	"math/rand"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/huffman"
)

const limit = 6 * time.Second

// slowLengths is Huffman by sorting every tree, by weight and smallest symbol, before every merge.
func slowLengths(frequencies [256]int) [256]int {
	type tree struct {
		weight  int
		symbols []int
	}
	var trees []tree
	var lengths [256]int
	for symbol, weight := range frequencies {
		if weight > 0 {
			trees = append(trees, tree{weight, []int{symbol}})
		}
	}
	if len(trees) == 1 {
		lengths[trees[0].symbols[0]] = 1
	}
	for len(trees) > 1 {
		slices.SortFunc(trees, func(a, b tree) int {
			return cmp.Or(cmp.Compare(a.weight, b.weight), slices.Min(a.symbols)-slices.Min(b.symbols))
		})
		symbols := slices.Concat(trees[0].symbols, trees[1].symbols)
		for _, symbol := range symbols {
			lengths[symbol]++
		}
		trees = append(trees[2:], tree{trees[0].weight + trees[1].weight, symbols})
	}
	return lengths
}

func randomFrequencies(random *rand.Rand) [256]int {
	var frequencies [256]int
	for range 1 + random.Intn([]int{6, 256}[random.Intn(2)]) {
		frequencies[random.Intn(256)] = 1 + random.Intn([]int{4, 1_000}[random.Intn(2)])
	}
	return frequencies
}

// words returns the code of each used symbol, as text.
func words(lengths [256]int) []string {
	var all []string
	for symbol, code := range must(huffman.CanonicalCodes(lengths)) {
		if lengths[symbol] > 0 {
			all = append(all, fmt.Sprintf("%0*b", lengths[symbol], code))
		}
	}
	return all
}

func TestLengthsMatchASlowHuffmanWithTheSameTieRule(t *testing.T) {
	random := rand.New(rand.NewSource(1))
	for range 200 {
		frequencies := randomFrequencies(random)
		check(t, fmt.Sprintf("CodeLengths %v", frequencies), must(huffman.CodeLengths(frequencies)), slowLengths(frequencies))
	}
	var sevens, eights [256]int
	for i := range sevens {
		sevens[i], eights[i] = 7, 8
	}
	check(t, "CodeLengths of equal frequencies", must(huffman.CodeLengths(sevens)), eights)
	check(t, "CodeLengths of nothing", must(huffman.CodeLengths([256]int{})), [256]int{})
}

func TestTiesGoToTheTreeWithTheSmallestSymbol(t *testing.T) {
	// 10 and 20 merge first
	check(t, "CodeLengths of three", must(huffman.CodeLengths([256]int{10: 1, 20: 1, 30: 1})), [256]int{10: 2, 20: 2, 30: 1})
	// then {10, 20} weighs as much as 40, and holds a smaller symbol
	frequencies := [256]int{10: 1, 20: 1, 30: 1, 40: 2}
	check(t, "CodeLengths of four", must(huffman.CodeLengths(frequencies)), slowLengths(frequencies))
}

func TestCanonicalCodesFollowLengthThenSymbol(t *testing.T) {
	// the example of RFC 1951
	lengths := [256]int{'A': 3, 'B': 3, 'C': 3, 'D': 3, 'E': 3, 'F': 2, 'G': 4, 'H': 4}
	check(t, "the codes", words(lengths), []string{"010", "011", "100", "101", "110", "00", "1110", "1111"})
	check(t, "the code of an unused byte", must(huffman.CanonicalCodes(lengths))['Z'], uint64(0))
}

func TestCanonicalCodesArePrefixFree(t *testing.T) {
	random := rand.New(rand.NewSource(2))
	for range 100 {
		codes := words(must(huffman.CodeLengths(randomFrequencies(random))))
		slices.Sort(codes) // a prefix would come right before a longer code
		for i := range len(codes) - 1 {
			if strings.HasPrefix(codes[i+1], codes[i]) {
				t.Errorf("%s is a prefix of %s", codes[i], codes[i+1])
			}
		}
	}
}

func TestBadTablesAreErrors(t *testing.T) {
	check(t, "an incomplete code", must(huffman.CanonicalCodes([256]int{5: 3}))[5], uint64(0))
	for what, lengths := range map[string][256]int{
		"three lengths of 1": {1: 1, 2: 1, 3: 1},
		"a length of 63":     {0: 63},
		"a negative length":  {0: -1},
	} {
		if _, err := huffman.CanonicalCodes(lengths); err == nil {
			t.Errorf("CanonicalCodes accepted %s", what)
		}
	}
	if _, err := huffman.CodeLengths([256]int{3: -2}); err == nil {
		t.Error("CodeLengths accepted a negative frequency")
	}
}

func TestRoundTripsWithAnOptimalNumberOfBits(t *testing.T) {
	random := rand.New(rand.NewSource(3))
	for round := range 300 {
		alphabet := 1 + random.Intn([]int{3, 256}[round%2])
		data := make([]byte, random.Intn(300))
		var frequencies [256]int
		for i := range data {
			data[i] = byte(255 - random.Intn(alphabet)*(256/alphabet))
			frequencies[data[i]]++
		}
		optimal := 0
		for symbol, length := range slowLengths(frequencies) {
			optimal += frequencies[symbol] * length
		}
		archive := huffman.Encode(data)
		check(t, fmt.Sprintf("BitCount for %v", data), archive.BitCount, optimal)
		check(t, "the number of bytes", len(archive.Bits), (optimal+7)/8)
		if restored := must(huffman.Decode(archive)); !bytes.Equal(restored, data) {
			t.Fatalf("Decode = %v, want %v", restored, data)
		}
	}
}

func TestEdgeInputs(t *testing.T) {
	empty := huffman.Encode(nil)
	check(t, "the bits of nothing", empty.BitCount+len(empty.Bits)+len(must(huffman.Decode(empty))), 0)
	same := bytes.Repeat([]byte{0xE9}, 1_001)
	one := huffman.Encode(same)
	check(t, "BitCount of one value", one.BitCount, 1_001)
	check(t, "Lengths of one value", one.Lengths, [256]int{0xE9: 1})
	check(t, "Decode of one value", must(huffman.Decode(one)), same)
	everything := make([]byte, 768)
	for i := range everything {
		everything[i] = byte(i)
	}
	check(t, "Decode of every value", must(huffman.Decode(huffman.Encode(everything))), everything)
	check(t, "Bits with zeros at the end", huffman.Encode([]byte{1, 2, 2}).Bits, []byte{0b0110_0000})
}

func TestDeepTreesFromFibonacciFrequencies(t *testing.T) {
	frequencies := [256]int{1, 1}
	for i := 2; i < 45; i++ {
		frequencies[i] = frequencies[i-1] + frequencies[i-2]
	}
	lengths := must(huffman.CodeLengths(frequencies))
	check(t, "CodeLengths", lengths, slowLengths(frequencies))
	check(t, "the longest and the shortest", lengths[0]*100+lengths[44], 4401)
	codes := must(huffman.CanonicalCodes(lengths))
	check(t, "the last code", slices.Max(codes[:]), uint64(1<<44-1))
}

func TestCodesLongerThan32BitsAreRead(t *testing.T) {
	var lengths [256]int
	for i := range 40 {
		lengths[i] = i + 1
	}
	// the code of 39 is thirty-nine 1s and a 0
	archive := huffman.Archive{Lengths: lengths, BitCount: 80, Bits: []byte{255, 255, 255, 255, 254, 255, 255, 255, 255, 254}}
	check(t, "Decode", must(huffman.Decode(archive)), []byte{39, 39})
}

func TestDamagedArchivesAreErrors(t *testing.T) {
	data := []byte{5, 5, 5, 9, 9, 7}
	good := huffman.Encode(data)
	check(t, "Decode of the good archive", must(huffman.Decode(good)), data)
	single := [256]int{65: 1}
	check(t, "Decode of AA", must(huffman.Decode(huffman.Archive{Lengths: single, BitCount: 2, Bits: []byte{0}})), []byte("AA"))
	crowded := good.Lengths
	crowded[100] = 1
	for what, damaged := range map[string]huffman.Archive{
		"more bits than there are":    {Lengths: good.Lengths, BitCount: 8*len(good.Bits) + 1, Bits: good.Bits},
		"a negative bit count":        {Lengths: good.Lengths, BitCount: -1, Bits: good.Bits},
		"the 2-bit code of 7 cut":     {Lengths: good.Lengths, BitCount: good.BitCount - 1, Bits: good.Bits},
		"too many short codes":        {Lengths: crowded, BitCount: good.BitCount, Bits: good.Bits},
		"a 1 when the only code is 0": {Lengths: single, BitCount: 2, Bits: []byte{0b0100_0000}},
		"bits without any code":       {BitCount: 1, Bits: []byte{0}},
	} {
		if _, err := huffman.Decode(damaged); err == nil {
			t.Errorf("Decode accepted %s", what)
		}
	}
}

// ---- scale ----

func TestFortyMegabytesEachWay(t *testing.T) {
	random := rand.New(rand.NewSource(4))
	data := make([]byte, 40<<20)
	for i := range data {
		switch r := random.Intn(100); {
		case r < 50:
			data[i] = 'e'
		case r < 75:
			data[i] = 't'
		case r < 90:
			data[i] = byte('a' + random.Intn(26))
		default:
			data[i] = byte(random.Intn(256))
		}
	}
	var archive huffman.Archive
	within(t, limit, func() { archive = huffman.Encode(data) })
	if archive.BitCount >= 4*len(data) {
		t.Errorf("BitCount = %d, want less than half of the data", archive.BitCount)
	}
	within(t, limit, func() {
		if !bytes.Equal(must(huffman.Decode(archive)), data) {
			t.Error("the bytes changed on the way")
		}
	})
}
