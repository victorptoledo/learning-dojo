# Hash Ring (TypeScript)

A consistent hash ring places every node at `virtualNodes` points and every key at one point,
all on the same circle of 64-bit hash values. A key belongs to the **first node point at or
after the key's point**, wrapping around past the largest value to the smallest.

`hash64(text)` is given in `hashing.ts`: the first 8 bytes of the MD5 of the UTF-8 text, as an
unsigned `bigint` (a `number` cannot hold 64 bits). Order points by that value: `<` works
between two `bigint`s.

## `new HashRing(virtualNodes)`

- Rejects `virtualNodes < 1` with `RangeError`.
- `add(node)`: places the node at the points `hash64(node + "#" + i)` for `i` from `0` to
  `virtualNodes - 1`. Adding a node twice changes nothing. A blank name throws `RangeError`.
- `remove(node)`: removes its points; an unknown node is ignored.
- `nodes()`: the node names, sorted, as a new array the caller may change freely.
- `nodeFor(key)`: the owner of the key. An empty ring throws `Error`.
- `nodesFor(key, count)`: the owner followed by the next **distinct** nodes clockwise, the
  replicas of the key. Never more than the number of nodes; `count` 0 gives an empty list, a
  negative `count` throws `RangeError`.

## The properties the tests check

- The same key always maps to the same node.
- With 4 nodes and 200 virtual nodes each, every node owns between 18 % and 32 % of 20,000
  keys.
- Adding a fourth node moves between 15 % and 35 % of the keys, and **every** moved key moves
  to the new node.
- Removing a node moves **only** the keys it owned.

> Tip: JavaScript has no sorted map: keep one sorted array of points and write a small binary
> search for the first point at or after `h`; an index equal to the length means you have
> passed the end of the circle, so take index 0. For `nodesFor`, walk the whole circle from
> that index with `%`, collecting names in a `Set` until it has `count` of them.
