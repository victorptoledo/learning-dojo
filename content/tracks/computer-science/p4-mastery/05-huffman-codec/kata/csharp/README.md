# Huffman Codec (C#)

Write a lossless compressor for bytes with **canonical Huffman codes**, the entropy coder
inside DEFLATE (zip, gzip, PNG), JPEG and many others. Everything is in `Huffman.cs`, as static
methods.

## Functions

- `Frequencies(data)`: how many times each byte value occurs, a dictionary from the byte to its
  count.
- `Entropy(data)`: the Shannon entropy in **bits per byte**, `-Σ p·log2(p)`; 0 for empty input.
  No lossless code can average fewer bits per symbol.
- `CodeLengths(frequencies)`: the length of each symbol's code in an **optimal** prefix code,
  built with Huffman's algorithm: repeatedly merge the two lightest subtrees; each merge adds
  one bit to every symbol inside. A single symbol gets length 1; no symbols, an empty
  dictionary. Ties may be broken any way: every Huffman code has the same total cost.
- `CanonicalCodes(lengths)`: the bit strings, assigned **canonically**: sort symbols by
  `(length, symbol)`, give the first all zeros, and each next one the previous code plus one,
  shifted left when the length grows. Only the lengths need to be stored, not the tree.
- `Encode(data)` and `Decode(blob)`, with this format (empty data encodes to no bytes):

| Bytes | Content |
| --- | --- |
| 1 | number of symbols minus 1 |
| 2 per symbol, by symbol | the symbol, then its code length |
| 4 | the original length, big-endian |
| rest | the codes, bit by bit, most significant bit first, padded with `0` bits to a whole byte |

For example `aaaabbc` has lengths `a: 1, b: 2, c: 2`, codes `0`, `10`, `11`, and encodes to
`02 61 01 62 02 63 02 00 00 00 07 0A C0`.

`Decode` throws `InvalidDataException` for a truncated header, a repeated symbol or a zero
length in the table, or data that ends before the original length is reached.

Run the visible tests with `dotnet test`. The hidden tests also compare your code lengths with
the optimal cost for random frequencies, and decode damaged data.
