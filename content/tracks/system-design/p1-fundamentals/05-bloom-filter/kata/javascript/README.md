# Bloom Filter (TypeScript)

A Bloom filter is an array of `m` bits and `k` hash functions. `add` sets `k` bits;
`mightContain` answers `false` if any of them is 0 (the item was **never** added) and `true`
otherwise (it was **probably** added).

## The bit positions

`hash128(text)` is given in `hashing.ts`: two unsigned 64-bit `bigint`s from the MD5 of the
text. Derive the `k` positions with **double hashing** (Kirsch and Mitzenmacher): for `i` from
`0` to `k - 1`,

```text
position(i) = (h1 + i * h2) mod m
```

## `new BloomFilter(bits, hashes)`

- `bits` and `hashes` must be at least 1 (`RangeError`).
- `add(item)`, `mightContain(item)`. The array holds real bits: a `Uint8Array` of
  `Math.ceil(m / 8)` bytes, not an array of `m` booleans.
- `bitCount()` is `m`, `hashCount()` is `k`, `bitsSet()` is how many bits are 1 now.
- `itemsAdded()` counts the calls to `add` (the filter cannot tell repeats apart).
- `expectedFalsePositiveRate()`: `(1 − e^(−k·n/m))^k` with `n = itemsAdded()`; `0` when empty.

## `BloomFilter.forCapacity(expectedItems, falsePositiveRate)`

Sizes the filter for `n` items at rate `p`:

```text
m = ceil(−n · ln p / (ln 2)²)        k = max(1, round(m / n · ln 2))
```

`forCapacity(1000, 0.01)` has 9,586 bits and 7 hashes. `n` below 1, `p` not strictly between 0
and 1, or an `m` of 2^31 or more throw `RangeError`.

The tests add 10,000 items to `forCapacity(10_000, 0.01)` and check that **none** of them is
reported missing and that fewer than 2 % of 100,000 other strings are reported present.

> Tip: bit `p` lives in byte `p >> 3` under the mask `1 << (p & 7)`. Do the sum and the `%` on
> `bigint`s and only then convert the small result with `Number(...)`: a `number` would lose
> the low bits.
