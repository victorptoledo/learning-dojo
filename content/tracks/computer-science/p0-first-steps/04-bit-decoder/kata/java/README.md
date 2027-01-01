# Bit Decoder (Java)

Write the encodings of the previous lesson by hand, with nothing but integers, shifts and
masks. Everything goes in `Bits.java`, as static methods.

## Two's complement

The width goes from 1 to 64 bits; any other width throws `IllegalArgumentException`. Remember
that Java uses only the low 6 bits of a shift count on a `long`, so `1L << 64` is 1, not 0.

| Function | Returns |
| --- | --- |
| `String encodeTwos(long value, int width)` | the `width`-bit two's complement pattern of `value` as `0` and `1` characters, most significant bit first. `IllegalArgumentException` if `value` does not fit (the range is −2ʷ⁻¹ to 2ʷ⁻¹ − 1) |
| `long decodeTwos(String bits)` | the signed value of a pattern; `_` separators are ignored (`"1111_1011"` is −5). `IllegalArgumentException` for a pattern without digits, with more than 64 digits or with any other character |
| `long wrap(long value, int width)` | what a signed `width`-bit integer holds after `value` overflows it: 2³¹ in 32 bits is −2³¹, and 255 in 8 bits is −1 |

## IEEE 754 binary32

`decodeF32(int word)` splits a 32-bit word into the record `Float32`, which is already declared
in the starter. Every `int` is a valid word, and a word with the top bit set is a negative
`int`: `>>>` shifts without copying the sign.

| Field | Meaning |
| --- | --- |
| `sign` | bit 31 |
| `biasedExponent` | bits 30–23, as stored |
| `fraction` | bits 22–0, as stored |
| `kind` | `ZERO`, `SUBNORMAL`, `NORMAL`, `INFINITY` or `NAN` |
| `exponent` | the real power of two: `biased − 127` for normal numbers, `−126` for subnormals, an empty `OptionalInt` otherwise |
| `value` | the number as a `double` (exact: every binary32 is a binary64); NaN for NaN, signed zero and infinity kept |

```java
Bits.decodeF32(0x40490FDB)
// Float32[sign=0, biasedExponent=128, fraction=4788187, kind=NORMAL, exponent=OptionalInt[1], value=3.1415927410125732]
```

## UTF-8

| Function | Returns |
| --- | --- |
| `byte[] utf8Encode(int codePoint)` | the one to four UTF-8 bytes of a code point. `IllegalArgumentException` for negative values, values above U+10FFFF and surrogates (U+D800–U+DFFF) |
| `List<Integer> utf8Decode(byte[] data)` | the code points of `data`. `MalformedUtf8Exception` (already written) with the byte **offset** of the problem for malformed input: a stray continuation byte, a truncated sequence, a bad continuation byte, an **overlong** encoding (a code point encoded with more bytes than it needs, such as `C0 80` for U+0000), a surrogate, or a value above U+10FFFF |

A Java `byte` is signed, so `0xE2` arrives as −30: `b & 0xFF` gives the value from 0 to 255.

For a stray continuation byte or an impossible lead byte the offset is the one of that byte.
For a bad continuation byte it is the offset of the byte that should have been a continuation,
and for everything else the offset of the lead byte.

## Rules and tests

Do the bit work yourself. The hidden tests read your source and reject `Float.intBitsToFloat`,
`ByteBuffer`, `String.getBytes`, `new String(...)`, `StandardCharsets`,
`Integer.toBinaryString` and its relatives, and `parseInt` or `parseLong`. `Math.scalb(m, e)`
(m × 2ᵉ) is allowed and is the easiest way to build the floating-point value.

Run the visible tests with `mvn test` or from your IDE. The hidden tests compare your decoder
with the hardware on thousands of random words, and your UTF-8 functions with the ones of the
library.
