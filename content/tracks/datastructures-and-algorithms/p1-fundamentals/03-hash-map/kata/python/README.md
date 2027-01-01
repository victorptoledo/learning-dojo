# Hash Map (Python)

Write `ChainedHashMap[K, V]`, a hash map with **separate chaining**: an array of buckets, each
the head of a singly linked list of entries. Do not use a `dict` or a `set` inside it. The
entry class you need is up to you.

```python
ages = ChainedHashMap[str, int]()
ages.put("ada", 36)  # None (no previous value)
ages.put("ada", 37)  # 36
ages.get("ada")  # 37
ages.remove("ada")  # 37
ages.get("ada")  # None
```

## The rules

- A new map has **16 buckets** (`bucket_count()`), and the bucket count is always a power of
  two.
- The bucket of a key is `spread(hash(key)) & (bucket_count - 1)` with
  `spread(h) = h ^ (h >> 16)`. The mask also works for the negative numbers that `hash` can
  return.
- Inside a bucket, keys are compared with `==`, never `is`.
- After a `put` that **adds** a key, if `size > bucket_count * 0.75`, the bucket count doubles
  and every entry is moved to its bucket in the new array.
- A key of `None` raises `ValueError`; values of `None` are allowed.

## Methods

| Method | Returns |
| --- | --- |
| `put(key, value)` | the previous value, or `None` |
| `get(key)` | the value, or `None` when the key is missing |
| `key in map` | whether the key is present (also when its value is `None`) |
| `remove(key)` | the removed value, or `None` |
| `len(map)` | the number of keys |
| `bucket_count()` | the length of the bucket list |
| `longest_chain()` | the number of entries in the longest bucket (for the tests) |
| `keys()` | all keys as a list, in any order |

## What the hidden tests check

- Random operations against a `dict`.
- Keys whose hash is always the same still work (slowly), because `==` decides.
- After 100,000 keys the bucket count is 262,144 (`size <= 0.75 × buckets` after every put).
- 65,536 integer keys that are multiples of 65,536 keep `longest_chain()` small: they only
  differ in their high bits, so without `spread` they would all land in bucket 0.
- 200,000 puts and 200,000 gets finish within a time limit.

> Tip: insert new entries at the **head** of the chain: it is O(1) and the order inside a
> bucket does not matter.
