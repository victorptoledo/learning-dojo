# Bloom Filter (Go)

A Bloom filter is an array of `m` bits and `k` hash functions. `Add` sets `k` bits;
`MightContain` answers `false` if any of them is 0 (the item was **never** added) and `true`
otherwise (it was **probably** added).

## The bit positions

`Hash128(text)` is given in `hashing.go`: two `uint64`s from the MD5 of the text. Derive the
`k` positions with **double hashing** (Kirsch and Mitzenmacher): for `i` from `0` to `k - 1`,

```text
position(i) = ((h1 + i * h2) mod 2^64) mod m
```

## `NewBloomFilter(bits, hashes int) (*BloomFilter, error)`

- `bits` and `hashes` must be at least 1, or it returns an error.
- `Add(item)`, `MightContain(item)`. The array holds real bits: a slice of `(m + 63) / 64`
  words, not `m` booleans.
- `BitCount()` is `m`, `HashCount()` is `k`, `BitsSet()` is how many bits are 1 now.
- `ItemsAdded()` counts the calls to `Add` (the filter cannot tell repeats apart).
- `ExpectedFalsePositiveRate()`: `(1 − e^(−k·n/m))^k` with `n = ItemsAdded()`; `0` when empty.

## `ForCapacity(expectedItems int64, falsePositiveRate float64) (*BloomFilter, error)`

Sizes the filter for `n` items at rate `p`:

```text
m = ceil(−n · ln p / (ln 2)²)        k = max(1, round(m / n · ln 2))
```

`ForCapacity(1000, 0.01)` has 9,586 bits and 7 hashes. `n` below 1, `p` not strictly between 0
and 1, or an `m` of 2^31 or more return an error.

The tests add 10,000 items to `ForCapacity(10_000, 0.01)` and check that **none** of them is
reported missing and that fewer than 2 % of 100,000 other strings are reported present.

> Tip: bit `p` lives in word `p / 64` under the mask `1 << (p % 64)`, and `bits.OnesCount64`
> counts the ones of a word. `h1 + i*h2` may overflow a `uint64`, which wraps around: that is
> fine, it is still a good spread.
