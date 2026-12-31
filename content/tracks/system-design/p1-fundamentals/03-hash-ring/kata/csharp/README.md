# Hash Ring (C#)

A consistent hash ring places every node at `virtualNodes` points and every key at one point,
all on the same circle of 64-bit hash values. A key belongs to the **first node point at or
after the key's point**, wrapping around past the largest value to the smallest.

`Hashing.Hash64(text)` is given: the first 8 bytes of the MD5 of the UTF-8 text, as a `ulong`.
Order points by that number.

## `HashRing(int virtualNodes)`

- Rejects `virtualNodes < 1` with an `ArgumentException` (or a subclass, such as
  `ArgumentOutOfRangeException`).
- `Add(node)`: places the node at the points `Hash64(node + "#" + i)` for `i` from `0` to
  `virtualNodes - 1`. Adding a node twice changes nothing. A `null` or blank name throws
  `ArgumentException`.
- `Remove(node)`: removes its points; an unknown node is ignored.
- `Nodes`: the node names, sorted (ordinal), as a list the caller cannot use to change the
  ring.
- `NodeFor(key)`: the owner of the key. An empty ring throws `InvalidOperationException`.
- `NodesFor(key, count)`: the owner followed by the next **distinct** nodes clockwise, the
  replicas of the key. Never more than the number of nodes; `count` 0 gives an empty list, a
  negative `count` throws `ArgumentException`.

## The properties the tests check

- The same key always maps to the same node.
- With 4 nodes and 200 virtual nodes each, every node owns between 18 % and 32 % of 20,000
  keys.
- Adding a fourth node moves between 15 % and 35 % of the keys, and **every** moved key moves
  to the new node.
- Removing a node moves **only** the keys it owned.

> Tip: a `SortedList<ulong, string>` keeps the points in order, but it has no "first key at or
> after": write a small binary search over its `Keys`. An index equal to `Count` means you have
> passed the end of the circle, so take index 0. For `NodesFor`, walk the whole circle from
> that index with `%`, collecting names until you have `count` of them.
