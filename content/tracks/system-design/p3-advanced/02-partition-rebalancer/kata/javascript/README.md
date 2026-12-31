# Partition Rebalancer (TypeScript)

A cluster splits its keys into `P` **fixed partitions**: `partitionFor(key)` is
`Number(hash64(key) % BigInt(P))` (`hash64` is given in `hashing.ts` and returns a `bigint`)
and never changes. What changes is which node **owns** each partition. `PartitionMap` keeps
that assignment balanced while moving as little as possible.

## `new PartitionMap(partitions)`

At least 1 partition (`RangeError`). There are no nodes yet.

## `addNode(node)` → the moves

- The **first** node owns every partition and nothing moves: an empty list.
- With `N` nodes already, the new node must end with `P / (N + 1)` partitions (integer
  division). Take them one at a time: each time from the node that owns the **most** partitions
  (ties: the smallest name), and from that node its **highest-numbered** partition. Each move
  is a `{ partition, from, to }`, in the order made.
- Adding a node that is already there throws `RangeError`.

## `removeNode(node)` → the moves

- The node's partitions, **lowest-numbered first**, each go to the node that owns the
  **fewest** partitions at that moment (ties: the smallest name).
- An unknown node throws `RangeError`; removing the last node throws `Error` (its data would
  have nowhere to go).

## Queries

- `ownerOf(partition)`, `nodeFor(key)`: the owner (no nodes: `Error`; a partition out of range:
  `RangeError`).
- `assignment()`: a new `Map` of every node (sorted by name) with the array of its partitions
  (ascending); a node may own none when there are more nodes than partitions.

## What the rules guarantee

- Every partition has exactly one owner, and two nodes never differ by more than one partition.
- Adding a node moves partitions **only to** the new node; removing one moves them **only
  from** the removed node. Nothing else moves, so the data copied is the minimum.

Example with 6 partitions: `n1` owns 0–5; adding `n2` moves 5, 4 and 3 to it; adding `n3` moves
2 (from `n1`, which ties with `n2` and has the smaller name) and then 5 (from `n2`). Removing
`n2` (which owns 3 and 4) moves 3 to `n1` and 4 to `n3`.

> Tip: keep an array of owners indexed by partition and a `Map<string, number[]>` from node to
> its partitions in ascending order, so `pop()` gives the highest one. Go over the nodes in
> sorted order and replace the best only on a strict `<` or `>`: ties then keep the smallest
> name.
