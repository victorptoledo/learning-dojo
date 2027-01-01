package bitcodec_test

import (
	"bytes"
	"errors"
	"go/ast"
	"math"
	"math/rand"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
	"testing"

	"dojo/bitcodec"
)

func TestEncodeTwos(t *testing.T) {
	for _, c := range []struct {
		value int64
		width int
		want  string
	}{
		{5, 8, "00000101"}, {-1, 8, "11111111"}, {-128, 8, "10000000"}, {127, 8, "01111111"},
		{0, 1, "0"}, {-1, 1, "1"}, {-2, 16, "1111111111111110"}, {math.MinInt64, 64, "1" + strings.Repeat("0", 63)},
	} {
		if got, err := bitcodec.EncodeTwos(c.value, c.width); err != nil || got != c.want {
			t.Errorf("EncodeTwos(%d, %d) = %q, %v; want %q", c.value, c.width, got, err, c.want)
		}
	}
}

func TestEncodeTwosRejectsWhatDoesNotFit(t *testing.T) {
	for _, c := range []struct {
		value int64
		width int
	}{{128, 8}, {-129, 8}, {1, 1}, {1 << 31, 32}, {0, 0}, {0, 65}, {0, -1}} {
		if got, err := bitcodec.EncodeTwos(c.value, c.width); err == nil {
			t.Errorf("EncodeTwos(%d, %d) = %q, want an error", c.value, c.width, got)
		}
	}
}

func TestDecodeTwos(t *testing.T) {
	for bits, want := range map[string]int64{
		"0": 0, "1": -1, "01111111": 127, "10000000": -128,
		"1000_0000_0000_0000_0000_0000_0000_0000": math.MinInt32,
		"0" + strings.Repeat("1", 63):             math.MaxInt64,
	} {
		if got, err := bitcodec.DecodeTwos(bits); err != nil || got != want {
			t.Errorf("DecodeTwos(%q) = %d, %v; want %d", bits, got, err, want)
		}
	}
	for _, bits := range []string{"", "_", "102", "0b101", " 1", strings.Repeat("0", 65)} {
		if got, err := bitcodec.DecodeTwos(bits); err == nil {
			t.Errorf("DecodeTwos(%q) = %d, want an error", bits, got)
		}
	}
}

func TestTwosComplementRoundTrip(t *testing.T) {
	random := rand.New(rand.NewSource(7))
	for range 500 {
		width := 2 + random.Intn(63)
		value := int64(random.Uint64()) >> (64 - width)
		bits, err := bitcodec.EncodeTwos(value, width)
		if err != nil || len(bits) != width {
			t.Fatalf("EncodeTwos(%d, %d) = %q, %v", value, width, bits, err)
		}
		if got, err := bitcodec.DecodeTwos(bits); err != nil || got != value {
			t.Fatalf("DecodeTwos(%q) = %d, %v; want %d", bits, got, err, value)
		}
		pattern, _ := strconv.ParseUint(bits, 2, 64)
		if want := uint64(value) << (64 - width) >> (64 - width); pattern != want {
			t.Fatalf("EncodeTwos(%d, %d) = %q, want %b", value, width, bits, want)
		}
	}
}

func TestWrap(t *testing.T) {
	for _, c := range []struct {
		value int64
		width int
		want  int64
	}{
		{1 << 31, 32, math.MinInt32}, {255, 8, -1}, {256, 8, 0}, {3_000_000_000, 32, -1_294_967_296},
		{-129, 8, 127}, {42, 32, 42}, {1, 1, -1}, {math.MinInt64, 64, math.MinInt64},
	} {
		if got, err := bitcodec.Wrap(c.value, c.width); err != nil || got != c.want {
			t.Errorf("Wrap(%d, %d) = %d, %v; want %d", c.value, c.width, got, err, c.want)
		}
	}
	for _, width := range []int{0, 65} {
		if got, err := bitcodec.Wrap(1, width); err == nil {
			t.Errorf("Wrap(1, %d) = %d, want an error", width, got)
		}
	}
}

func TestDecodeF32(t *testing.T) {
	type f = bitcodec.Float32
	for word, want := range map[uint32]f{
		0x3F800000: {0, 127, 0, bitcodec.Normal, 0, 1},
		0x3DCCCCCD: {0, 123, 0x4CCCCD, bitcodec.Normal, -4, float64(float32(0.1))},
		0xC0490FDB: {1, 128, 0x490FDB, bitcodec.Normal, 1, -float64(float32(math.Pi))},
		0x00000000: {0, 0, 0, bitcodec.Zero, 0, 0},
		0x00000001: {0, 0, 1, bitcodec.Subnormal, -126, math.SmallestNonzeroFloat32},
		0x007FFFFF: {0, 0, 0x7FFFFF, bitcodec.Subnormal, -126, float64(math.Float32frombits(0x7FFFFF))},
		0x00800000: {0, 1, 0, bitcodec.Normal, -126, math.Pow(2, -126)},
		0x7F800000: {0, 255, 0, bitcodec.Infinity, 0, math.Inf(1)},
		0xFF800000: {1, 255, 0, bitcodec.Infinity, 0, math.Inf(-1)},
	} {
		if got := bitcodec.DecodeF32(word); got != want {
			t.Errorf("DecodeF32(0x%08X) = %+v, want %+v", word, got, want)
		}
	}
}

func TestDecodeF32NegativeZero(t *testing.T) {
	got := bitcodec.DecodeF32(0x80000000)
	if got.Kind != bitcodec.Zero || got.Sign != 1 || got.Value != 0 || !math.Signbit(got.Value) {
		t.Errorf("DecodeF32(0x80000000) = %+v, want negative zero", got)
	}
}

func TestDecodeF32NaN(t *testing.T) {
	for _, word := range []uint32{0x7FC00000, 0x7F800001, 0xFFFFFFFF} {
		if got := bitcodec.DecodeF32(word); got.Kind != bitcodec.NaN || got.Exponent != 0 || !math.IsNaN(got.Value) {
			t.Errorf("DecodeF32(0x%08X) = %+v, want NaN", word, got)
		}
	}
}

func TestDecodeF32MatchesTheHardware(t *testing.T) {
	random := rand.New(rand.NewSource(32))
	for range 3000 {
		word := random.Uint32()
		got, want := bitcodec.DecodeF32(word), float64(math.Float32frombits(word))
		if got.Sign<<31|got.BiasedExponent<<23|got.Fraction != word {
			t.Fatalf("DecodeF32(0x%08X) = %+v: the fields do not make the word", word, got)
		}
		if got.Value != want && !(math.IsNaN(want) && math.IsNaN(got.Value)) {
			t.Fatalf("DecodeF32(0x%08X).Value = %v, want %v", word, got.Value, want)
		}
	}
}

func TestEncodeUTF8(t *testing.T) {
	for r, want := range map[rune]string{
		0x41: "A", 0: "\x00", 0xE9: "\xc3\xa9", 0x7FF: "\xdf\xbf", 0x800: "\xe0\xa0\x80", 0xFFFF: "\xef\xbf\xbf",
		0x1F600: "\xf0\x9f\x98\x80", 0x10FFFF: "\xf4\x8f\xbf\xbf",
	} {
		if got, err := bitcodec.EncodeUTF8(r); err != nil || string(got) != want {
			t.Errorf("EncodeUTF8(%U) = % x, %v; want % x", r, got, err, want)
		}
	}
	for _, r := range []rune{-1, 0x110000, 0xD800, 0xDFFF} {
		if got, err := bitcodec.EncodeUTF8(r); err == nil {
			t.Errorf("EncodeUTF8(%#x) = % x, want an error", r, got)
		}
	}
}

func TestUTF8MatchesTheLibrary(t *testing.T) {
	random := rand.New(rand.NewSource(8))
	limits := []int{0x80, 0x800, 0xD800, 0x110000}
	for round := range 2000 {
		r := rune(random.Intn(limits[round%4]))
		if r >= 0xD800 && r <= 0xDFFF {
			continue
		}
		want := []byte(string(r))
		if got, err := bitcodec.EncodeUTF8(r); err != nil || !bytes.Equal(got, want) {
			t.Fatalf("EncodeUTF8(%U) = % x, %v; want % x", r, got, err, want)
		}
		if got, err := bitcodec.DecodeUTF8(want); err != nil || !slices.Equal(got, []rune{r}) {
			t.Fatalf("DecodeUTF8(% x) = %U, %v; want %U", want, got, err, r)
		}
	}
}

func TestDecodeUTF8AMixedString(t *testing.T) {
	for _, text := range []string{"José paid 5 € 😀", ""} {
		if got, err := bitcodec.DecodeUTF8([]byte(text)); err != nil || !slices.Equal(got, []rune(text)) {
			t.Errorf("DecodeUTF8(%q) = %U, %v", text, got, err)
		}
	}
}

func TestDecodeUTF8ReportsTheOffset(t *testing.T) {
	for _, c := range []struct {
		problem, data string
		offset        int
	}{
		{"a continuation byte without a lead", "\x80", 0}, {"truncated", "\xc3", 0},
		{"truncated after two bytes", "\xe2\x82", 0}, {"a bad continuation", "\xc3A", 1},
		{"a bad second continuation", "\xe2\x82A", 2}, {"an overlong NUL", "\xc0\x80", 0},
		{"an overlong slash", "\xe0\x80\xaf", 0}, {"overlong in four bytes", "\xf0\x80\x80\x80", 0},
		{"a surrogate", "\xed\xa0\x80", 0}, {"above U+10FFFF", "\xf4\x90\x80\x80", 0}, {"never valid", "\xff", 0},
	} {
		t.Run(c.problem, func(t *testing.T) {
			got, err := bitcodec.DecodeUTF8([]byte("ok" + c.data))
			var malformed *bitcodec.MalformedError
			if !errors.As(err, &malformed) {
				t.Fatalf("DecodeUTF8 = %U, %v; want a *MalformedError", got, err)
			}
			if malformed.Offset != 2+c.offset {
				t.Errorf("offset %d, want %d", malformed.Offset, 2+c.offset)
			}
		})
	}
}

func TestStructureNoShortcuts(t *testing.T) {
	files, _ := filepath.Glob("*.go")
	for _, name := range files {
		if strings.HasSuffix(name, "_test.go") {
			continue
		}
		file := source(t, name)
		for _, spec := range file.Imports {
			path, _ := strconv.Unquote(spec.Path.Value)
			if slices.Contains([]string{"unsafe", "encoding/binary", "unicode/utf8", "strconv", "math/bits"}, path) {
				t.Errorf("do the bit work yourself: %s imports %s", name, path)
			}
		}
		ast.Inspect(file, func(node ast.Node) bool {
			if literal, ok := node.(*ast.BasicLit); ok && strings.Contains(literal.Value, "%b") {
				t.Errorf("do the bit work yourself: %s formats with %%b", name)
			}
			call, ok := node.(*ast.CallExpr)
			if !ok {
				return true
			}
			if slice, ok := call.Fun.(*ast.ArrayType); ok {
				t.Errorf("do the bit work yourself: %s converts to []%s", name, exprName(slice.Elt))
			}
			if called := exprName(call.Fun); strings.HasSuffix(called, "Float32frombits") || called == "string" {
				t.Errorf("do the bit work yourself: %s calls %s", name, called)
			}
			return true
		})
	}
}
