# One Bit Is Enough

Practice for *Chunks and a Vector Index*. A vector with 1,536 numbers of 4 bytes needs 6 kB. With a million texts this is a large computer. A surprising trick: keep only the **sign** of each number, one bit. That is 192 bytes, and two of these are compared in no time. The answer is rough, so take more candidates than you need and sort
these few with the exact vectors. Write `bits.py` without any library.

- **`to_bits(vector) -> int`**: one bit for each number, 1 when it is **above** zero. The first number of the vector is the lowest bit.
- **`distance(a, b) -> int`**: in how many bits two of these numbers differ. (`int` has a method `bit_count`.)
- **`cosine(a, b) -> float`**: the exact similarity of two vectors. For a vector with only zeros: `0.0`.

**`class BitIndex(dimensions)`**

- `add(key, vector)`: the same key again replaces the old vector. A wrong number of dimensions: `ValueError`.
- `search(query, k, more=4) -> list[tuple[str, float]]`: takes the `k * more` keys with the smallest **bit** distance (the same distance: by key), sorts these by `cosine`, the best first (the same: by key), and returns the first `k` with their cosine.
- `vector_reads`: how many exact vectors all searches together have looked at. A search must not touch more than its candidates: on a real server they are on the disk.

**`recall(found, truth) -> float`**: which part of the keys in `truth` is also in `found`, both lists of keys. An empty `truth`: `1.0`. So you can measure what the trick costs you.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
