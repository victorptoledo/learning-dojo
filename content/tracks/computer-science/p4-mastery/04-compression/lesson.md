# Information, Entropy and Compression

Every zip file, PNG, video stream and database page relies on compression. Underneath is a small,
beautiful theory: how much information data really contains, and how close a code can get to
that limit.

## Information and entropy

Claude Shannon (1948) defined the information in an event of probability `p` as
`-log2(p)` bits: rare events tell you more. The **entropy** of a source is the average:

```text
H = -Σ p(x) · log2 p(x)      bits per symbol
```

- A fair coin: 1 bit. A coin that lands heads 99 % of the time: about 0.08 bits.
- Uniform bytes (random or encrypted data): 8 bits per byte, so they **do not compress**.
- English text measured byte by byte: about 4.5 bits per character; with context (whole words,
  grammar) far less, which is why better models compress better.

**Source coding theorem**: no lossless code can average fewer than `H` bits per symbol, and good
codes get within one bit of it (within a fraction of a bit when they code blocks of symbols).
Compression is therefore **modelling** (predicting the next symbol well) plus **coding** (spending
about `-log2(p)` bits on it).

A counting argument shows the limit from the other side: there are fewer short files than long
ones, so no lossless compressor can shrink every input. Some inputs must grow.

## Entropy coders

### Huffman coding

David Huffman (1952) found the optimal **prefix code**, a code where no codeword starts another,
so a stream decodes without separators:

1. Count each symbol's frequency.
2. Put every symbol in a priority queue as a one-node tree, weighted by its frequency.
3. Repeatedly remove the two lightest trees and merge them under a new node whose weight is
   their sum.
4. A symbol's code is its path from the root (left 0, right 1); frequent symbols end up near the
   root with short codes.

```text
a:4  b:2  c:1        merge c+b → (3)      merge (3)+a → root (7)
                         /\                    /   \
                        c  b                  a    (3)      a = 0, b = 11, c = 10
                                                   / \
                                                  c   b
```

**Canonical Huffman codes** keep only each symbol's code **length** and rebuild the codes in a
fixed order (by length, then symbol), so a file stores a small table of lengths instead of a
tree. DEFLATE, JPEG and HPACK in HTTP/2 do this.

Huffman codes spend a whole number of bits per symbol, which wastes up to one bit when one
symbol is very likely. **Arithmetic coding** and **asymmetric numeral systems (ANS)** code
fractional bits and reach entropy almost exactly; zstd and modern video codecs use them.

### Run-length encoding

Replace runs with a count: `AAAAABBB` → `5A3B`. Simple and good for images with flat areas,
fax, and columns in analytic databases (sorted or low-cardinality data).

## Dictionary coders: LZ77 and friends

Lempel and Ziv (1977) exploit **repetition** instead of symbol frequencies: emit a reference
`(distance back, length)` to an earlier copy in a sliding window, or a literal when there is
none.

```text
"the cat and the hat"  →  the cat and (12 back, 4 long)h(16 back, 2 long)
```

- **DEFLATE** (zip, gzip, PNG, HTTP `Content-Encoding: gzip`) is LZ77 followed by Huffman coding
  of the literals and references.
- **LZ4** and **Snappy** skip the entropy stage for speed: gigabytes per second, used in
  databases, Kafka and file systems.
- **zstd** combines LZ77 with ANS, has levels from very fast to very strong, and supports
  dictionaries trained on small, similar messages (API payloads).
- **Brotli** (HTTP) adds a built-in dictionary of common web text.
- **Burrows-Wheeler** (bzip2) reorders text so that similar contexts cluster, then uses
  move-to-front and Huffman coding.

## Lossy compression

When the data is for human senses, throw away what people do not notice:

- **JPEG**: change colour space, split into 8×8 blocks, apply the discrete cosine transform,
  **quantise** (round away high frequencies: the lossy step), then run-length and Huffman code.
- **Audio** (MP3, AAC, Opus): psychoacoustic models drop sounds masked by louder ones.
- **Video** (H.264, H.265, AV1): predict each frame from earlier ones (motion vectors) and
  code only the difference, plus a transform as in JPEG.

Lossy compression has a **rate-distortion** trade-off: fewer bits, more error. Never use it for
data that must be exact.

## Compression in systems

- **Order matters**: compress, then encrypt. Encrypted data looks random and does not compress.
  Compressing secrets next to attacker-controlled text can leak them through the size (the CRIME
  and BREACH attacks on TLS and HTTP).
- **Trade-offs**: ratio against CPU and latency. Fast codecs (LZ4, zstd level 1) for hot paths
  and storage engines; strong ones (zstd 19, Brotli 11, xz) for archives and static assets.
- **Columnar formats** (Parquet, ORC) compress well because a column holds similar values;
  they add dictionary encoding, run-length and delta encoding before a general codec.
- **Already compressed** data (JPEG, MP4, zip) does not shrink again; do not waste CPU on it.

## Summary

- Entropy, `-Σ p log2 p`, is the lower bound on bits per symbol for lossless coding.
- Huffman's algorithm builds optimal prefix codes; canonical codes store only lengths.
  Arithmetic coding and ANS go below a bit per symbol.
- LZ77-style coders replace repeats with back-references; DEFLATE, LZ4, zstd and Brotli are
  combinations of these ideas with different speed and ratio.
- Lossy codecs transform, quantise and entropy-code what people perceive.
- Compress before encrypting, choose codecs for the workload, and do not recompress compressed
  data.

## Further reading

- Claude Shannon, "A Mathematical Theory of Communication" (1948): <https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf>
- RFC 1951, "DEFLATE Compressed Data Format Specification": <https://www.rfc-editor.org/rfc/rfc1951>
- RFC 8878, "Zstandard Compression and the application/zstd Media Type": <https://www.rfc-editor.org/rfc/rfc8878>
- Colt McAnlis and Aleks Haecky, "Understanding Compression" (O'Reilly, 2016)
- Wikipedia, "Canonical Huffman code": <https://en.wikipedia.org/wiki/Canonical_Huffman_code>
