# Hash Map (Go)

Write `Map[K, V]` in the package `hashmap`, a hash map with **separate chaining**: an array of
buckets, each the head of a singly linked list of entries. Do not use the built-in `map` inside
it. The entry type you need is up to you.

```go
ages := hashmap.New[string, int](hash) // hash is a func(string) uint64
ages.Put("ada", 36)                    // 0, false (no previous value)
ages.Put("ada", 37)                    // 36, true
ages.Get("ada")                        // 37, true
ages.Delete("ada")                     // 37, true
ages.Get("ada")                        // 0, false
```

The caller provides the hash function. Keys are `comparable`.

## The rules

- A new map has **16 buckets** (`BucketCount()`), and the bucket count is always a power of
  two.
- The bucket of a key is `spread(hash(key)) & (bucketCount - 1)` with
  `spread(h) = h ^ (h >> 16)`.
- Inside a bucket, keys are compared with `==`.
- After a `Put` that **adds** a key, if `size > bucketCount * 0.75`, the bucket count doubles
  and every entry is moved to its bucket in the new array.
- The zero value is a valid key and a valid value.

## Methods

| Method | Returns |
| --- | --- |
| `Put(key, value)` | the previous value and `true`, or the zero value and `false` |
| `Get(key)` | the value and `true`, or the zero value and `false` |
| `Has(key)` | whether the key is present |
| `Delete(key)` | the removed value and `true`, or the zero value and `false` |
| `Len()` | the number of keys |
| `BucketCount()` | the length of the bucket slice |
| `LongestChain()` | the number of entries in the longest bucket (for the tests) |
| `Keys()` | all keys as a slice, in any order |

## What the hidden tests check

- Random operations against a `map`.
- Keys whose hash is always the same still work (slowly), because `==` decides.
- After 100,000 keys the bucket count is 262,144 (`size <= 0.75 × buckets` after every put).
- 65,536 integer keys that are multiples of 65,536 keep `LongestChain()` small: they only
  differ in their high bits, so without `Spread` they would all land in bucket 0.
- A million puts and a million gets finish within a time limit.

> Tip: insert new entries at the **head** of the chain: it is O(1) and the order inside a
> bucket does not matter.
