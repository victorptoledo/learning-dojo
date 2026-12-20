An order that lives for months collects hundreds of events, and every load replays them all.
A snapshot stores the state at one version, so a load reads the snapshot and only the events
after it. `Order.snapshot()` and `Order.from(snapshot, later)` are given.

Write two classes.

**`SnapshotStore`**: `put(snapshot)` keeps it as the order's latest unless the store already has
one at the same or a later version (snapshots only move forward), and counts each kept one in the
public field `writes`; `latest(orderId)` returns an `Optional`.

**`SnapshottingRepository(store, snapshots, every)`**: like `OrderRepository`, plus:

- `every` below 1 is an `IllegalArgumentException`.
- `load(id)` starts from the latest snapshot and loads only the events after its version; with no
  snapshot, it loads the whole stream; `null` if there is nothing.
- `save(order)` appends the pending events, then takes one snapshot if the stream's version
  crossed a multiple of `every` (from 9 to 10, or from 7 to 23). One save takes at most one
  snapshot, at the version it ends on.

> [!NOTE]
> A snapshot is a cache, never the truth: the events stay, and a snapshot can always be thrown
> away and rebuilt. That is also why a schema change to the snapshot costs little and a change to
> an event costs a lot, as the next stage shows.
