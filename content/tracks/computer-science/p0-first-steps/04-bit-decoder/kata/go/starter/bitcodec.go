// Package bitcodec turns bits into numbers and text by hand: two's complement, IEEE 754
// binary32 and UTF-8.
package bitcodec

import "fmt"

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
	panic("todo write EncodeTwos()")
}

// DecodeTwos returns the signed value of a two's complement pattern; underscores are ignored.
func DecodeTwos(bits string) (int64, error) {
	panic("todo write DecodeTwos()")
}

// Wrap returns what a signed width-bit integer holds after value overflows it.
func Wrap(value int64, width int) (int64, error) {
	panic("todo write Wrap()")
}

// DecodeF32 splits a 32-bit word into the fields of an IEEE 754 binary32 value.
func DecodeF32(word uint32) Float32 {
	panic("todo write DecodeF32()")
}

// EncodeUTF8 returns the UTF-8 bytes of one Unicode scalar value.
func EncodeUTF8(codePoint rune) ([]byte, error) {
	panic("todo write EncodeUTF8()")
}

// DecodeUTF8 returns the code points of UTF-8 data.
func DecodeUTF8(data []byte) ([]rune, error) {
	panic("todo write DecodeUTF8()")
}
