package huffman_test

import (
	"bytes"
	"errors"
	"maps"
	"math"
	"math/rand"
	"slices"
	"strings"
	"testing"

	"dojo/huffman"
)

var (
	sample     = []byte("aaaabbc")
	sampleBlob = []byte{2, 97, 1, 98, 2, 99, 2, 0, 0, 0, 7, 0x0A, 0xC0}
)

func allBytes() []byte {
	all := make([]byte, 256)
	for i := range all {
		all[i] = byte(i)
	}
	return all
}

// optimalCost is the weighted length of any Huffman code: the sum of every merge.
func optimalCost(weights []int) int {
	cost := 0
	for len(weights) > 1 {
		slices.Sort(weights)
		merged := weights[0] + weights[1]
		cost += merged
		weights = append(weights[2:], merged)
	}
	return cost
}

func TestFrequencies(t *testing.T) {
	if got := huffman.Frequencies(sample); !maps.Equal(got, map[byte]int{'a': 4, 'b': 2, 'c': 1}) {
		t.Errorf("Frequencies(%s) = %v", sample, got)
	}
	if got := huffman.Frequencies(nil); len(got) != 0 {
		t.Errorf("Frequencies(nil) = %v, want an empty map", got)
	}
}

func TestEntropy(t *testing.T) {
	for _, c := range []struct {
		data []byte
		want float64
	}{
		{nil, 0}, {[]byte("aaaa"), 0}, {allBytes(), 8}, {[]byte("aabb"), 1}, {sample, 1.3787834934861753},
	} {
		if got := huffman.Entropy(c.data); math.IsNaN(got) || math.Abs(got-c.want) > 1e-9 {
			t.Errorf("Entropy(%q) = %v, want %v", c.data, got, c.want)
		}
	}
}

func TestCodeLengthsAreOptimal(t *testing.T) {
	random := rand.New(rand.NewSource(7))
	for range 30 {
		frequencies := map[byte]int{}
		for size := 2 + random.Intn(39); len(frequencies) < size; {
			frequencies[byte(random.Intn(256))] = 1 + random.Intn(1000)
		}
		lengths := huffman.CodeLengths(frequencies)
		if len(lengths) != len(frequencies) {
			t.Fatalf("CodeLengths gives %d symbols, want %d", len(lengths), len(frequencies))
		}
		cost, kraft := 0, 0.0
		for symbol, length := range lengths {
			cost += frequencies[symbol] * length
			kraft += math.Pow(2, -float64(length))
		}
		if want := optimalCost(slices.Collect(maps.Values(frequencies))); cost != want {
			t.Fatalf("the code costs %d bits, the optimal one %d", cost, want)
		}
		if math.Abs(kraft-1) > 1e-9 {
			t.Fatalf("the sum of 2^-length is %v, want 1: this is not a complete prefix code", kraft)
		}
	}
}

func TestSingleSymbolAndEmpty(t *testing.T) {
	if got := huffman.CodeLengths(map[byte]int{65: 10}); !maps.Equal(got, map[byte]int{65: 1}) {
		t.Errorf("one symbol: CodeLengths = %v, want length 1", got)
	}
	if got := huffman.CodeLengths(nil); len(got) != 0 {
		t.Errorf("no symbols: CodeLengths = %v, want an empty map", got)
	}
}

func TestCanonicalCodesGoByLengthThenSymbol(t *testing.T) {
	want := map[byte]string{2: "00", 5: "01", 7: "10", 1: "110", 9: "111"}
	if got := huffman.CanonicalCodes(map[byte]int{5: 2, 1: 3, 9: 3, 2: 2, 7: 2}); !maps.Equal(got, want) {
		t.Errorf("CanonicalCodes() = %v, want %v", got, want)
	}
}

func TestNoCodeIsTheStartOfAnother(t *testing.T) {
	frequencies := map[byte]int{}
	for s := range 30 {
		frequencies[byte(s)] = s + 1
	}
	words := slices.Sorted(maps.Values(huffman.CanonicalCodes(huffman.CodeLengths(frequencies))))
	if len(words) != 30 {
		t.Fatalf("got %d codes, want 30", len(words))
	}
	for i := 1; i < len(words); i++ {
		if strings.HasPrefix(words[i], words[i-1]) {
			t.Errorf("%s starts %s", words[i-1], words[i])
		}
	}
}

func TestEncodeFormat(t *testing.T) {
	for _, c := range []struct{ data, want []byte }{
		{sample, sampleBlob}, {nil, nil}, {[]byte("zzz"), []byte{0, 122, 1, 0, 0, 0, 3, 0}},
	} {
		if got := huffman.Encode(c.data); !bytes.Equal(got, c.want) {
			t.Errorf("Encode(%q) = % x, want % x", c.data, got, c.want)
		}
	}
}

func TestDecodeInvertsEncode(t *testing.T) {
	if got, err := huffman.Decode(sampleBlob); err != nil || !bytes.Equal(got, sample) {
		t.Errorf("Decode(% x) = %q, %v; want %q", sampleBlob, got, err, sample)
	}
	inputs := [][]byte{nil, allBytes(), bytes.Repeat(allBytes(), 3)}
	random := rand.New(rand.NewSource(42))
	const alphabet = "etaoin shrdlu\n\x00\xff"
	for _, size := range []int{1, 2, 10, 1000, 5000} {
		data := make([]byte, size)
		for i := range data {
			data[i] = alphabet[random.Intn(len(alphabet))]
		}
		inputs = append(inputs, data)
	}
	for _, data := range inputs {
		if got, err := huffman.Decode(huffman.Encode(data)); err != nil || !bytes.Equal(got, data) {
			t.Errorf("the round trip changes %d bytes (error %v)", len(data), err)
		}
	}
}

func TestCompressionTracksEntropy(t *testing.T) {
	text := bytes.Repeat([]byte("it was the best of times, it was the worst of times, "), 40)
	blob := huffman.Encode(text)
	size := float64(len(text))
	payload := float64(len(blob)-(1+2*len(huffman.Frequencies(text))+4)) * 8
	h := huffman.Entropy(text)
	if payload < h*size || payload >= (h+1)*size+8 {
		t.Errorf("%v bits for an entropy of %v per byte over %v bytes", payload, h, size)
	}
	if float64(len(blob)) >= size*0.6 {
		t.Errorf("%d bytes from %v, want less than 60%%", len(blob), size)
	}
}

func TestDecodeRejectsDamage(t *testing.T) {
	for name, blob := range map[string][]byte{
		"truncated header": sampleBlob[:5],
		"truncated data":   sampleBlob[:len(sampleBlob)-1],
		"repeated symbol":  {1, 97, 1, 97, 1, 0, 0, 0, 1, 0},
		"zero length":      {1, 97, 1, 98, 0, 0, 0, 0, 1, 0},
	} {
		if got, err := huffman.Decode(blob); !errors.Is(err, huffman.ErrCorrupt) {
			t.Errorf("%s: Decode = %q, %v; want ErrCorrupt", name, got, err)
		}
	}
}
