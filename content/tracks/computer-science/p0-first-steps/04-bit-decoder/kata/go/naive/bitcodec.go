// Package bitcodec turns bits into numbers and text by hand: two's complement, IEEE 754
// binary32 and UTF-8.
package bitcodec

import (
	"errors"
	"fmt"
	"math"
	"strings"
)

// A Kind is the class of a binary32 value.
type Kind string

const (
	Zero      Kind = "zero"
	Subnormal Kind = "subnormal"
	Normal    Kind = "normal"
	Infinity  Kind = "infinity"
	NaN       Kind = "nan"
)

// Float32 holds the parts of a binary32 value. Exponent is 0 for zero, infinity and NaN.
type Float32 struct {
	Sign, BiasedExponent, Fraction uint32
	Kind                           Kind
	Exponent                       int
	Value                          float64
}

// A MalformedError reports bytes that are not UTF-8, with the offset of the problem.
type MalformedError struct {
	Problem string
	Offset  int
}

func (e *MalformedError) Error() string {
	return fmt.Sprintf("%s at offset %d", e.Problem, e.Offset)
}

// EncodeTwos returns the width-bit two's complement pattern of value, as 0 and 1 characters.
func EncodeTwos(value int64, width int) (string, error) {
	wrapped, err := Wrap(value, width)
	if err != nil {
		return "", err
	}
	if wrapped != value {
		return "", fmt.Errorf("%d does not fit in %d bits", value, width)
	}
	var bits strings.Builder
	for i := width - 1; i >= 0; i-- {
		bits.WriteByte('0' + byte(value>>i&1))
	}
	return bits.String(), nil
}

// DecodeTwos returns the signed value of a two's complement pattern; underscores are ignored.
func DecodeTwos(bits string) (int64, error) {
	digits := strings.ReplaceAll(bits, "_", "")
	if digits == "" || len(digits) > 64 || strings.Trim(digits, "01") != "" {
		return 0, fmt.Errorf("not a bit pattern: %q", bits)
	}
	var value int64
	if digits[0] == '1' {
		value = -1 // the sign bit fills everything above it
	}
	for i := range len(digits) {
		value = value<<1 | int64(digits[i]&1) // '0' is 0x30 and '1' is 0x31
	}
	return value, nil
}

// Wrap returns what a signed width-bit integer holds after value overflows it.
func Wrap(value int64, width int) (int64, error) {
	if width < 1 || width > 64 {
		return 0, fmt.Errorf("the width must be from 1 to 64: %d", width)
	}
	unused := 64 - width
	return value << unused >> unused, nil
}

// DecodeF32 splits a 32-bit word into the fields of an IEEE 754 binary32 value.
func DecodeF32(word uint32) Float32 {
	f := Float32{Sign: word >> 31, BiasedExponent: word >> 23 & 0xFF, Fraction: word & 0x7F_FFFF}
	significand := float64(f.Fraction)
	switch {
	case f.BiasedExponent == 0xFF && f.Fraction == 0:
		f.Kind, f.Value = Infinity, math.Inf(1)
	case f.BiasedExponent == 0xFF:
		f.Kind, f.Value = NaN, math.NaN()
	case f.BiasedExponent == 0 && f.Fraction == 0:
		f.Kind = Zero
	case f.BiasedExponent == 0:
		f.Kind, f.Exponent = Subnormal, -126
		f.Value = math.Ldexp(significand, -126-23)
	default:
		f.Kind, f.Exponent = Normal, int(f.BiasedExponent)-127
		f.Value = math.Abs(float64(math.Float32frombits(word)))
	}
	if f.Sign == 1 {
		f.Value = -f.Value
	}
	return f
}

// EncodeUTF8 returns the UTF-8 bytes of one Unicode scalar value.
func EncodeUTF8(codePoint rune) ([]byte, error) {
	r := codePoint
	switch {
	case !isScalar(r):
		return nil, errors.New("not a Unicode scalar value")
	case r < 0x80:
		return []byte{byte(r)}, nil
	case r < 0x800:
		return []byte{0xC0 | byte(r>>6), continuation(r)}, nil
	case r < 0x10000:
		return []byte{0xE0 | byte(r>>12), continuation(r >> 6), continuation(r)}, nil
	default:
		return []byte{0xF0 | byte(r>>18), continuation(r >> 12), continuation(r >> 6), continuation(r)}, nil
	}
}

// DecodeUTF8 returns the code points of UTF-8 data.
func DecodeUTF8(data []byte) ([]rune, error) {
	var points []rune
	for i := 0; i < len(data); {
		r, size, err := readSequence(data, i)
		if err != nil {
			return nil, err
		}
		points = append(points, r)
		i += size
	}
	return points, nil
}

func isScalar(r rune) bool {
	return r >= 0 && r <= 0x10FFFF && (r < 0xD800 || r > 0xDFFF)
}

// continuation puts the low six bits in a 10xxxxxx byte.
func continuation(r rune) byte {
	return 0x80 | byte(r&0x3F)
}

// shape tells how many bytes start with this lead byte, and the smallest code point that
// needs them; the size is 0 for a byte that cannot start a sequence.
func shape(lead byte) (size int, smallest rune) {
	switch {
	case lead < 0x80:
		return 1, 0
	case lead&0xE0 == 0xC0:
		return 2, 0x80
	case lead&0xF0 == 0xE0:
		return 3, 0x800
	case lead&0xF8 == 0xF0:
		return 4, 0x10000
	}
	return 0, 0
}

func readSequence(data []byte, start int) (rune, int, error) {
	lead := data[start]
	size, smallest := shape(lead)
	if size == 1 {
		return rune(lead), 1, nil
	}
	if size == 0 {
		return 0, 0, &MalformedError{"invalid lead byte", start}
	}
	if start+size > len(data) {
		return 0, 0, &MalformedError{"truncated sequence", start}
	}
	r := rune(lead & (0x7F >> size))
	for i := start + 1; i < start+size; i++ {
		if data[i]&0xC0 != 0x80 {
			return 0, 0, &MalformedError{"invalid continuation byte", i}
		}
		r = r<<6 | rune(data[i]&0x3F)
	}
	if r < smallest {
		return 0, 0, &MalformedError{"overlong encoding", start}
	}
	if !isScalar(r) {
		return 0, 0, &MalformedError{"not a Unicode scalar value", start}
	}
	return r, size, nil
}
