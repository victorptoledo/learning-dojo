# Partition Rebalancer (Python)

A cluster splits its keys into `P` **fixed partitions**: `partition_for(key)` is
`hash64(key) % P` (`hash64` is given in `hashing.py`) and never changes. What changes is which
node **owns** each partition. `PartitionMap` keeps that assignment balanced while moving as
little as possible.

## `PartitionMap(partitions)`

At least 1 partition (`ValueError`). There are no nodes yet.

## `add_node(node)` → the moves

- The **first** node owns every partition and nothing moves: an empty list.
- With `N` nodes already, the new node must end with `P / (N + 1)` partitions (integer
  division). Take them one at a time: each time from the node that owns the **most** partitions
  (ties: the smallest name), and from that node its **highest-numbered** partition. Each move
  is a `Move(partition, source, target)`, in the order made.
- Adding a node that is already there raises `ValueError`.

## `remove_node(node)` → the moves

- The node's partitions, **lowest-numbered first**, each go to the node that owns the
  **fewest** partitions at that moment (ties: the smallest name).
- An unknown node raises `ValueError`; removing the last node raises `RuntimeError` (its data
  would have nowhere to go).

## Queries

- `owner_of(partition)`, `node_for(key)`: the owner (no nodes: `RuntimeError`; a partition out
  of range: `ValueError`).
- `assignment()`: a new dict of every node (sorted by name) with the list of its partitions
  (ascending); a node may own none when there are more nodes than partitions.

## What the rules guarantee

- Every partition has exactly one owner, and two nodes never differ by more than one partition.
- Adding a node moves partitions **only to** the new node; removing one moves them **only
  from** the removed node. Nothing else moves, so the data copied is the minimum.

Example with 6 partitions: `n1` owns 0–5; adding `n2` moves 5, 4 and 3 to it; adding `n3` moves
2 (from `n1`, which ties with `n2` and has the smaller name) and then 5 (from `n2`). Removing
`n2` (which owns 3 and 4) moves 3 to `n1` and 4 to `n3`.

> Tip: keep a list of owners indexed by partition and a dict from node to its sorted list of
> partitions, so `pop()` gives the highest one and `bisect.insort` keeps the order.
> `min(nodes, key=lambda node: (len(owned[node]), node))` finds the poorest node with the tie
> rule built in; for the richest, use `-len(...)`.
