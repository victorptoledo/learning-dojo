# Hash Map (TypeScript)

Write `ChainedHashMap<K, V>`, a hash map with **separate chaining**: an array of buckets, each
the head of a singly linked list of entries. Do not use a `Map`, a `Set` or a plain object as a
dictionary inside it. The entry type you need is up to you.

```ts
const ages = new ChainedHashMap<string, number>(stringKeys);
ages.set("ada", 36); // undefined (no previous value)
ages.set("ada", 37); // 36
ages.get("ada"); // 37
ages.delete("ada"); // 37
ages.get("ada"); // undefined
```

JavaScript objects have no hash code, so the map receives a `KeyType<K>` (given in
`keyType.ts`): its `hash(key)` returns an unsigned 32-bit number and its `equals(a, b)`
compares two keys. `stringKeys` and `numberKeys` are ready to use.

## The rules

- A new map has **16 buckets** (the getter `bucketCount`), and the bucket count is always a
  power of two.
- The bucket of a key is `spread(hash(key)) & (bucketCount - 1)` with
  `spread(h) = h ^ (h >>> 16)`.
- Inside a bucket, keys are compared with the `equals` of the `KeyType`, never `===`.
- After a `set` that **adds** a key, if `size > bucketCount * 0.75`, the bucket count doubles
  and every entry is moved to its bucket in the new array.
- Values of `undefined` are allowed when `V` allows them: `has` tells them apart from a missing
  key.

## Methods

| Method | Returns |
| --- | --- |
| `set(key, value)` | the previous value, or `undefined` |
| `get(key)` | the value, or `undefined` when the key is missing |
| `has(key)` | whether the key is present (also when its value is `undefined`) |
| `delete(key)` | the removed value, or `undefined` |
| `size` (getter) | the number of keys |
| `bucketCount` (getter) | the length of the bucket array |
| `longestChain()` | the number of entries in the longest bucket (for the tests) |
| `keys()` | all keys as an array, in any order |

## What the hidden tests check

- Random operations against a `Map`.
- Keys whose hash is always the same still work (slowly), because `equals` decides.
- After 100,000 keys the bucket count is 262,144 (`size <= 0.75 × buckets` after every put).
- 65,536 number keys that are multiples of 65,536 keep `longestChain()` small: they only differ
  in their high bits, so without `spread` they would all land in bucket 0.
- A million sets and a million gets finish within a time limit.

> Tip: insert new entries at the **head** of the chain: it is O(1) and the order inside a
> bucket does not matter.
