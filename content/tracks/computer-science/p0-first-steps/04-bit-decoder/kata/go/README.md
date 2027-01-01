# Bit Decoder (Go)

Write the encodings of the previous lesson by hand, with nothing but integers, shifts and
masks. Everything goes in `bitcodec.go`, package `bitcodec`.

## Two's complement

The width goes from 1 to 64 bits; any other width returns an error. In Go, shifting an `int64`
left by 64 gives 0, and shifting a negative `int64` to the right copies the sign bit.

| Function | Returns |
| --- | --- |
| `EncodeTwos(value int64, width int) (string, error)` | the `width`-bit two's complement pattern of `value` as `0` and `1` characters, most significant bit first. An error if `value` does not fit (the range is −2ʷ⁻¹ to 2ʷ⁻¹ − 1) |
| `DecodeTwos(bits string) (int64, error)` | the signed value of a pattern; `_` separators are ignored (`"1111_1011"` is −5). An error for a pattern without digits, with more than 64 digits or with any other character |
| `Wrap(value int64, width int) (int64, error)` | what a signed `width`-bit integer holds after `value` overflows it: 2³¹ in 32 bits is −2³¹, and 255 in 8 bits is −1 |

## IEEE 754 binary32

`DecodeF32(word uint32) Float32` splits a 32-bit word into the struct already declared in the
starter. Every `uint32` is a valid word, and `>>` on a `uint32` brings in zeros.

| Field | Meaning |
| --- | --- |
| `Sign` | bit 31 |
| `BiasedExponent` | bits 30–23, as stored |
| `Fraction` | bits 22–0, as stored |
| `Kind` | `Zero`, `Subnormal`, `Normal`, `Infinity` or `NaN` |
| `Exponent` | the real power of two: `biased − 127` for normal numbers, `−126` for subnormals, 0 otherwise |
| `Value` | the number as a `float64` (exact: every binary32 is a binary64); NaN for NaN, signed zero and infinity kept |

```go
DecodeF32(0x40490FDB)
// {Sign:0 BiasedExponent:128 Fraction:4788187 Kind:normal Exponent:1 Value:3.1415927410125732}
```

## UTF-8

| Function | Returns |
| --- | --- |
| `EncodeUTF8(codePoint rune) ([]byte, error)` | the one to four UTF-8 bytes of a code point. An error for negative values, values above U+10FFFF and surrogates (U+D800–U+DFFF) |
| `DecodeUTF8(data []byte) ([]rune, error)` | the code points of `data`. A `*MalformedError` (already written) with the byte **offset** of the problem for malformed input: a stray continuation byte, a truncated sequence, a bad continuation byte, an **overlong** encoding (a code point encoded with more bytes than it needs, such as `C0 80` for U+0000), a surrogate, or a value above U+10FFFF |

For a stray continuation byte or an impossible lead byte the offset is the one of that byte.
For a bad continuation byte it is the offset of the byte that should have been a continuation,
and for everything else the offset of the lead byte.

## Rules and tests

Do the bit work yourself. The hidden tests read your source and reject `math.Float32frombits`,
`unsafe`, `encoding/binary`, `unicode/utf8`, `strconv`, `%b`, and conversions between strings
and runes. `math.Ldexp(m, e)` (m × 2ᵉ) is allowed and is the easiest way to build the
floating-point value.

Run the visible tests with `go test ./...`. The hidden tests compare your decoder with the
hardware on thousands of random words, and your UTF-8 functions with the ones of the library.
