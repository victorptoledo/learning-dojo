# Bit Decoder (TypeScript)

Write the encodings of the previous lesson by hand, with nothing but integers, shifts and
masks. Everything goes in `bits.ts`.

## Two's complement

Values are `bigint`, because a `number` cannot hold every 64-bit integer. The width goes from 1
to 64 bits; any other width throws `RangeError`.

| Function | Returns |
| --- | --- |
| `encodeTwos(value, width): string` | the `width`-bit two's complement pattern of `value` as `0` and `1` characters, most significant bit first. `RangeError` if `value` does not fit (the range is −2ʷ⁻¹ to 2ʷ⁻¹ − 1) |
| `decodeTwos(bits): bigint` | the signed value of a pattern; `_` separators are ignored (`"1111_1011"` is −5). `SyntaxError` for a pattern without digits, with more than 64 digits or with any other character |
| `wrap(value, width): bigint` | what a signed `width`-bit integer holds after `value` overflows it: 2³¹ in 32 bits is −2³¹, and 255 in 8 bits is −1 |

## IEEE 754 binary32

`decodeF32(word)` splits a 32-bit word (0 to 2³² − 1, otherwise `RangeError`) into a `Float32`,
an interface already declared in the starter. The bit operators of JavaScript work on signed
32-bit integers, so a word with the top bit set turns negative: `>>>` gives the unsigned value.

| Field | Meaning |
| --- | --- |
| `sign` | bit 31 |
| `biasedExponent` | bits 30–23, as stored |
| `fraction` | bits 22–0, as stored |
| `kind` | `"zero"`, `"subnormal"`, `"normal"`, `"infinity"` or `"nan"` |
| `exponent` | the real power of two: `biased − 127` for normal numbers, `−126` for subnormals, `null` otherwise |
| `value` | the number as a `number` (exact: every binary32 is a binary64); NaN for NaN, signed zero and infinity kept |

```ts
decodeF32(0x40490fdb);
// { sign: 0, biasedExponent: 128, fraction: 4788187, kind: "normal", exponent: 1, value: 3.1415927410125732 }
```

## UTF-8

| Function | Returns |
| --- | --- |
| `utf8Encode(codePoint): Uint8Array` | the one to four UTF-8 bytes of a code point. `RangeError` for negative values, values above U+10FFFF and surrogates (U+D800–U+DFFF) |
| `utf8Decode(data): number[]` | the code points of `data`. `MalformedUtf8Error` (already written) with the byte **offset** of the problem for malformed input: a stray continuation byte, a truncated sequence, a bad continuation byte, an **overlong** encoding (a code point encoded with more bytes than it needs, such as `C0 80` for U+0000), a surrogate, or a value above U+10FFFF |

For a stray continuation byte or an impossible lead byte the offset is the one of that byte.
For a bad continuation byte it is the offset of the byte that should have been a continuation,
and for everything else the offset of the lead byte.

## Rules and tests

Do the bit work yourself. The hidden tests read your source and reject `DataView`,
`Float32Array`, `Math.fround`, `TextEncoder`, `TextDecoder`, `Buffer`, `BigInt.asIntN`,
`BigInt.asUintN`, `toString(2)` and `parseInt`. `m * 2 ** e` (m × 2ᵉ) is allowed and is the
easiest way to build the floating-point value.

Run the visible tests with `npm test`. The hidden tests compare your decoder with the hardware
on thousands of random words, and your UTF-8 functions with the ones of the library.
