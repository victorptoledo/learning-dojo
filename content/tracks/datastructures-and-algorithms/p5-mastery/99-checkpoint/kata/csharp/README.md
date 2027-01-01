# Huffman Archive (C#)

The final exam of the track is a small compressor: the core of DEFLATE (zip, gzip, PNG) without
the LZ77 half. You write `Huffman`, which turns bytes into an archive of **canonical Huffman
codes** and back. It needs a greedy algorithm with a proof behind it (Huffman's merge), a heap,
a tree walked without recursion, sorting by two keys, and bits packed and read with shifts.

```csharp
Archive archive = Huffman.Encode("abracadabra"u8.ToArray());
archive.BitCount;         // 23 bits instead of 88
archive.Lengths['a'];     // 1   (a is the most frequent byte)
Huffman.Decode(archive);  // the 11 bytes again
```

## 1. Code lengths: `CodeLengths(frequencies)`

`frequencies` has 256 entries, one per byte value. Build the Huffman tree greedily: start with
one tree per byte value whose frequency is above 0 and repeatedly merge the **two lightest
trees**. To make the result unique, compare trees by total frequency and then by the **smallest
byte value they contain** (the smaller one is lighter). A byte's code length is the depth of
its leaf.

- Unused byte values get length 0; if only one value is used, it gets length 1.
- `null`, a list that does not have 256 entries, or a negative frequency throws
  `ArgumentException` (or a subclass).

## 2. Canonical codes: `CanonicalCodes(lengths)`

The archive stores only the 256 lengths, so the codes must follow from them. Sort the used byte
values by **(length, value)**; the first gets code 0; each next one gets the previous code plus
1, shifted left by however much the length grew. Codes are returned right-aligned in a `long`
(the code `110` is `6`), with 0 for unused values. This is the scheme of RFC 1951:

| byte | A | B | C | D | E | F | G | H |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| length | 3 | 3 | 3 | 3 | 3 | 2 | 4 | 4 |
| code | 010 | 011 | 100 | 101 | 110 | 00 | 1110 | 1111 |

Lengths that cannot form a prefix code (three values of length 1), a length below 0 or above
`MaxLength` (62), or a list that does not have 256 entries throw `ArgumentException` (or a
subclass). An incomplete code (one value of length 3) is allowed.

## 3. Encoding: `Encode(data)`

Write the code of each byte, one after the other, **most significant bit first**: bit 0 of the
output is the top bit (`0x80`) of `Bits[0]`. `BitCount` is the number of bits written; the last
byte is padded with zero bits; `Bits` has exactly `(BitCount + 7) / 8` bytes. The empty input
gives no lengths, no bits and a bit count of 0.

## 4. Decoding: `Decode(archive)`

Read `BitCount` bits and turn them back into bytes. A damaged archive throws
`ArgumentException` (or a subclass): lengths that are invalid as above, a negative `BitCount`
or one larger than the bits it comes with, a run of bits that matches no code, or bits that end
in the middle of a code.

The record `Archive` is given. It holds immutable arrays, so nobody can change it.

## How it is graded

This is the final exam 🥋. The hidden tests check the lengths against a slow Huffman with the
same tie rule on 200 frequency tables (and 256 equal frequencies, which must give 8 bits each),
the canonical codes against RFC 1951 and for being prefix-free, that every archive uses exactly
the optimal number of bits, round trips of 300 random inputs and of the edges (empty, one
value, all 256 values), Fibonacci frequencies (a tree of 44 levels), damaged archives, and then
**20 MB** each way within 6 seconds: a string of `'0'` and `'1'`, or a dictionary lookup per
bit, does not make it.

> Tip: the canonical scheme gives every length a contiguous range of codes. When decoding, keep
> for each length the first code and how many codes it has: after reading each bit, the current
> value either falls in the range of its length (you have a byte) or you read one more bit.
