Reading a key that is not there touches every table. A **Bloom filter** per table answers
"definitely not here" from a few bits.

| Name | Does |
| --- | --- |
| `Bloom(items, fp_rate)` | `m = ceil(-items × ln(fp_rate) / ln(2)²)` bits (at least 1), `k = round(m / items × ln 2)` hashes (at least 1), and `.bits`, a `bytearray` of `ceil(m / 8)` bytes |
| `.add(key)` | sets the key's `k` bits |
| `.might_contain(key)` | `True` when all its bits are set: never wrong for an added key, wrong for others at about `fp_rate` |

The `k` positions: take the SHA-256 of the key; `h1` is its first 8 bytes and `h2` the next 8,
as big-endian numbers, with `h2`'s lowest bit set; position `i` is `(h1 + i × h2) mod m`
(double hashing). Bit `p` is bit `p mod 8` of byte `p // 8`.

In `LSM`, `.tables` now holds `(Table, Bloom)` pairs: every new table gets a filter with its
distinct keys at a 1% rate. `get` asks each table's filter first: a "no" adds one to
`.bloom_skips` and skips the table; otherwise `.table_reads` goes up by one and the table is
read.
