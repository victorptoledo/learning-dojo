# Bloom Filter (Python)

A Bloom filter is an array of `m` bits and `k` hash functions. `add` sets `k` bits;
`might_contain` answers `False` if any of them is 0 (the item was **never** added) and `True`
otherwise (it was **probably** added).

## The bit positions

`hash128(text)` is given in `hashing.py`: two unsigned 64-bit integers from the MD5 of the
text. Derive the `k` positions with **double hashing** (Kirsch and Mitzenmacher): for `i` from
`0` to `k - 1`,

```text
position(i) = (h1 + i * h2) mod m
```

## `BloomFilter(bits, hashes)`

- `bits` and `hashes` must be at least 1 (`ValueError`).
- `add(item)`, `might_contain(item)`. The array holds real bits: a `bytearray` of
  `(m + 7) // 8` bytes, not a list of `m` booleans.
- `bit_count()` is `m`, `hash_count()` is `k`, `bits_set()` is how many bits are 1 now.
- `items_added()` counts the calls to `add` (the filter cannot tell repeats apart).
- `expected_false_positive_rate()`: `(1 − e^(−k·n/m))^k` with `n = items_added()`; `0` when
  empty.

## `BloomFilter.for_capacity(expected_items, false_positive_rate)`

Sizes the filter for `n` items at rate `p`:

```text
m = ceil(−n · ln p / (ln 2)²)        k = max(1, round(m / n · ln 2))
```

`for_capacity(1000, 0.01)` has 9,586 bits and 7 hashes. `n` below 1, `p` not strictly between 0
and 1, or an `m` of 2^31 or more raise `ValueError`.

The tests add 10,000 items to `for_capacity(10_000, 0.01)` and check that **none** of them is
reported missing and that fewer than 2 % of 100,000 other strings are reported present.

> Tip: bit `p` lives in byte `p >> 3` under the mask `1 << (p & 7)`.
> `int.from_bytes(bits).bit_count()` counts the ones of the whole array at once.
