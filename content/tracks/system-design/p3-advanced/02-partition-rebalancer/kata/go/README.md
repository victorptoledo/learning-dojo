# Partition Rebalancer (Go)

A cluster splits its keys into `P` **fixed partitions**: `PartitionFor(key)` is
`Hash64(key) % P` (`Hash64` is given in `hashing.go` and returns a `uint64`) and never changes.
What changes is which node **owns** each partition. `Map` (package `partitions`) keeps that
assignment balanced while moving as little as possible.

## `NewMap(partitions int) (*Map, error)`

At least 1 partition, or it returns an error. There are no nodes yet.

## `AddNode(node)` → `([]Move, error)`

- The **first** node owns every partition and nothing moves: an empty list.
- With `N` nodes already, the new node must end with `P / (N + 1)` partitions (integer
  division). Take them one at a time: each time from the node that owns the **most** partitions
  (ties: the smallest name), and from that node its **highest-numbered** partition. Each move
  is a `Move{Partition, From, To}`, in the order made.
- Adding a node that is already there returns an error.

## `RemoveNode(node)` → `([]Move, error)`

- The node's partitions, **lowest-numbered first**, each go to the node that owns the
  **fewest** partitions at that moment (ties: the smallest name).
- An unknown node returns an error; removing the last node returns an error (its data would
  have nowhere to go).

## Queries

- `OwnerOf(partition)`, `NodeFor(key)`: the owner (an error when there are no nodes or the
  partition is out of range).
- `Assignment()`: a new `map[string][]int` from every node to its partitions (ascending); a
  node may own none when there are more nodes than partitions.

## What the rules guarantee

- Every partition has exactly one owner, and two nodes never differ by more than one partition.
- Adding a node moves partitions **only to** the new node; removing one moves them **only
  from** the removed node. Nothing else moves, so the data copied is the minimum.

Example with 6 partitions: `n1` owns 0–5; adding `n2` moves 5, 4 and 3 to it; adding `n3` moves
2 (from `n1`, which ties with `n2` and has the smaller name) and then 5 (from `n2`). Removing
`n2` (which owns 3 and 4) moves 3 to `n1` and 4 to `n3`.

> Tip: keep a slice of owners indexed by partition and a `map[string][]int` from node to its
> partitions in ascending order. Go visits a map in random order, so compare names too when two
> nodes tie. The highest partition is the last element of the slice; `slices.BinarySearch` and
> `slices.Insert` keep the order when you add one.
