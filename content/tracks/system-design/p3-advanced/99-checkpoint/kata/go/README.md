# Session-Consistent Store (Go)

A key-value store is split into **partitions**. Each one has a **leader** that takes the writes
and **followers** that copy the leader's replication log asynchronously. Reading from the
followers spreads the load, but it lets a user miss their own write or see time go backwards. A
failover can also lose writes the leader had already acknowledged. You write `Store` (package
`replicated`), the router in front of all of it, so that each session gets its guarantees and
nobody ever reads a lost write.

`Node`, `LogEntry`, `Token`, `Session`, `Failover`, `Hash64` and the three errors are given: do
not change them. A `Node` keeps a log of `LogEntry{Epoch, Position, Key, Value}` with positions
1, 2, 3, ... It can `Append` (as a leader), `Apply` the next entry (as a follower), list
`EntriesAfter` a position, `Get` a value and `TruncateTo` a position. The calls to a node that
is `Down` return `ErrNodeDown`, except `node.Position()` and `node.LastEpoch()`.

```go
store, err := replicated.NewStore([][]*replicated.Node{{a1, a2, a3}, {b1, b2, b3}})
ada := replicated.NewSession()
position, err := store.Put(ada, "profile:ada", "v2") // 7, on the leader of its partition
value, found, err := store.Get(ada, "profile:ada")   // "v2", even if no follower has it yet
```

## Partitions and writes

- `NewStore(partitions [][]*Node) (*Store, error)`: partition `i` is served by list `i`. Its
  first node leads **epoch 1**, which starts at position 0. An empty list, an empty partition
  or a node name used twice returns an error.
- `PartitionFor(key)` is `Hash64(key) % partitions` (`Hash64` returns a `uint64`).
- `LeaderOf(p)`, `EpochOf(p)`: a partition that does not exist returns an error.
- `Put(session, key, value)` appends on the partition's leader with the current epoch, sets the
  session's token for that partition to `Token{Epoch, Position}` and returns the position. If
  the leader is down, it returns `ErrLeaderUnavailable`. Writes never go anywhere else.

## Replication

- `Replicate(maxEntries)` (at least 1): for every partition whose leader is up, each follower
  that is up gets up to `maxEntries` entries after its own position, in order, through `Apply`.
  It returns how many entries were shipped in total. The position works like a consumer's
  offset in the leader's log.
- `Lag(node)`: the leader's position minus the node's (0 for the leader itself). An unknown
  name returns an error.

## Reads with session guarantees

`Get(session, key)` reads the partition from the **first follower in list order** that is up,
holds no lost writes (see below) and has a position of **at least** the session's token. If no
follower qualifies, it reads from the leader, and if the leader is down too, it returns
`ErrLeaderUnavailable`. Afterwards the session's token becomes the current epoch with the
higher of the token's position and the position of the node that answered. The result is
`(value, found, err)`.

That one rule gives you **read-your-writes** (a follower without your write is never used) and
**monotonic reads** (the token only moves forward, so a later read never goes to a node further
behind). A session without a token for the partition takes the first follower that is up and
usable, even a stale one. While the leader is down, the followers keep serving every session
they can.

## Failover

`Failover(p)` returns an error if the leader is up. Otherwise, it promotes the usable follower
that is up and has the **highest position** (ties: the earlier in the list), or returns
`ErrLeaderUnavailable` (and changes nothing) if there is none. The partition moves to the next
epoch, which **starts at the new leader's position**. The method returns
`Failover{Partition, OldLeader, NewLeader, Epoch, LostWrites}`, where `LostWrites` is how far
the old leader was ahead of the new one: writes that were acknowledged and are now gone.

### What survived

The positions of epoch `e` that are still part of the history are those up to the **smallest
start of every later epoch** (all of them, if `e` is the current epoch). That rule decides two
things:

- **Nodes.** A node whose last entry is from epoch `e` and whose position is beyond what
  survived of `e` holds lost writes. Such a node never answers a read and is never promoted.
  When `Replicate` reaches it, it is cut back with `TruncateTo(survived)` and then caught up
  like any follower. Count the dropped entries in `TruncatedEntries()`.
- **Sessions.** A session whose token (epoch `e`, some position) is from an older epoch and
  beyond what survived of `e` saw a write that no longer exists. No guarantee can be kept for
  it, so every `Get` and `Put` on that partition returns `ErrLostWrite`. The client starts a
  new session. A token that survived is still honoured.

Example: epoch 2 starts at 5 and epoch 3 at 3 (the second failover promoted a node that was
behind). Of epoch 1, only positions up to 3 survived. A session that wrote position 4 in epoch
1 is told about the loss, and a node with epoch-1 entries up to 5 is cut back to 3.

## What the grading tests check

Routing and positions per partition, replication in order and within the limit, both session
guarantees with the reads counted on each node, reads while the leader is down, the choice and
report of a failover, sessions and nodes across one failover and across a chain of them,
partitions failing over independently, and that two stores in the same process share nothing.

> Tip: per partition, keep the nodes, the current leader and a slice with the start of each
> epoch (epoch `e` is at index `e - 1`, so the later ones are `starts[e:]`). Two unexported
> helpers, one for what survived of an epoch and one for whether a node is usable, answer every
> question above.
