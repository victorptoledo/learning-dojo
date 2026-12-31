# Bloom Filter (C#)

A Bloom filter is an array of `m` bits and `k` hash functions. `Add` sets `k` bits;
`MightContain` answers `false` if any of them is 0 (the item was **never** added) and `true`
otherwise (it was **probably** added).

## The bit positions

`Hashing.Hash128(text)` is given: two `ulong`s from the MD5 of the text. Derive the `k`
positions with **double hashing** (Kirsch and Mitzenmacher): for `i` from `0` to `k - 1`,

```text
position(i) = ((h1 + i * h2) mod 2^64) mod m
```

## `BloomFilter(int bits, int hashes)`

- `bits` and `hashes` must be at least 1 (`ArgumentException`, or a subclass such as
  `ArgumentOutOfRangeException`).
- `Add(item)`, `MightContain(item)`.
- `BitCount` is `m`, `HashCount` is `k`, `BitsSet` is how many bits are 1 now (all three are
  properties).
- `ItemsAdded` counts the calls to `Add` (the filter cannot tell repeats apart).
- `ExpectedFalsePositiveRate()`: `(1 − e^(−k·n/m))^k` with `n = ItemsAdded`; `0` when empty.

## `BloomFilter.ForCapacity(long expectedItems, double falsePositiveRate)`

Sizes the filter for `n` items at rate `p`:

```text
m = ceil(−n · ln p / (ln 2)²)        k = max(1, round(m / n · ln 2))
```

`ForCapacity(1000, 0.01)` has 9,586 bits and 7 hashes. `n` below 1, `p` not strictly between 0
and 1, or an `m` that does not fit an `int` throw `ArgumentException`.

The tests add 10,000 items to `ForCapacity(10_000, 0.01)` and check that **none** of them is
reported missing and that fewer than 2 % of 100,000 other strings are reported present.

> Tip: `System.Collections.BitArray` gives you the bits by index. `h1 + i * h2` may overflow a
> `ulong`, which wraps around by default: that is fine, it is still a good spread.
