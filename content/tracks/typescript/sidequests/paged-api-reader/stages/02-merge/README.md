Several sources give sorted feeds: the same orders come from two regions, events from several
shards. Merge them without reading any of them in full.

```ts
mergeSorted<T>(sources: Iterable<AsyncIterable<T>>, compare: (a: T, b: T) => number): AsyncGenerator<T, void, undefined>
dedupeSorted<T>(source: AsyncIterable<T>, key: (item: T) => unknown): AsyncGenerator<T, void, undefined>
```

- `mergeSorted` holds **at most one item per source**: the next one of each, in a binary
  min-heap (write it: an array where the children of `i` are `2i + 1` and `2i + 2`). It takes
  the smallest, yields it, and pulls the next item from that source only when the consumer asks for the next one. With `k` sources
  each item costs `O(log k)`. On ties, the source that comes first in the list wins.
- Whatever stops the merge (the end, a consumer that breaks, a source that throws) every
  source still open is **closed** with its `return()`, so their `finally` blocks run and
  their connections are released. A `try`/`finally` around the loop does it.
- `dedupeSorted` drops an item whose key is the same (`Object.is`) as the key of the item
  right before it. After a merge, duplicates are neighbours, so this dedupes without keeping
  a `Set` of every key ever seen.
