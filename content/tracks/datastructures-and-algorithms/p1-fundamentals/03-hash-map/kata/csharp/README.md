# Hash Map (C#)

Write `ChainedHashMap<TKey, TValue>`, a hash map with **separate chaining**: an array of
buckets, each the head of a singly linked list of entries. Do not use `Dictionary` or any other
map inside it. The entry class you need is up to you.

```csharp
var ages = new ChainedHashMap<string, int>();
ages.Set("ada", 36);                   // true: a new key
ages.Set("ada", 37);                   // false: it replaced the value
ages.TryGetValue("ada", out var age);  // true, age is 37
ages.Remove("ada", out var removed);   // true, removed is 37
ages.TryGetValue("ada", out _);        // false
```

## The rules

- A new map has **16 buckets** (`BucketCount`), and the bucket count is always a power of two.
- The bucket of a key is `spread(key.GetHashCode()) & (bucketCount - 1)` with
  `spread(h) = h ^ (h >>> 16)`. The shift is `>>>`, not `>>`, because a hash code can be
  negative.
- Inside a bucket, keys are compared with `Equals`, never `==` (which compares references for a
  type parameter).
- After a `Set` that **adds** a key, if `size > bucketCount * 0.75`, the bucket count doubles
  and every entry is moved to its bucket in the new array.
- `null` keys throw `ArgumentNullException`; `null` values are allowed.

## Methods

| Method | Returns |
| --- | --- |
| `Set(key, value)` | `true` when it added the key, `false` when it replaced a value |
| `TryGetValue(key, out value)` | whether the key is present |
| `ContainsKey(key)` | whether the key is present |
| `Remove(key, out value)` | whether the key was present; `value` is what it had |
| `Count` | the number of keys |
| `BucketCount` | the length of the bucket array |
| `LongestChain()` | the number of entries in the longest bucket (for the tests) |
| `Keys` | all keys, in any order |

## What the hidden tests check

- Random operations against a `Dictionary`.
- Keys whose hash code is always the same still work (slowly), because `Equals` decides.
- After 100,000 keys the bucket count is 262,144 (`size <= 0.75 × buckets` after every put).
- 65,536 `int` keys that are multiples of 65,536 keep `LongestChain()` small: they only differ
  in their high bits, so without `spread` they would all land in bucket 0.
- A million sets and a million reads finish within a time limit.

> Tip: insert new entries at the **head** of the chain: it is O(1) and the order inside a
> bucket does not matter.
