However careful the consumer, replicas drift: an event lost while the connector was
reconfigured, a manual fix on the replica. Add a reconciliation against rows read from the
source (dicts with `id` and some columns).

**`reconcile(source_rows) -> Diff(missing, extra, changed)`**, each a sorted list of ids:

| List | Ids |
|---|---|
| `missing` | in the source, not in the replica |
| `extra` | in the replica, not in the source |
| `changed` | in both, with a different value in at least one of the replica's `columns()` |

Compare only the replica's columns: a source column the replica does not have is ignored, and
a replica column the source row lacks counts as `None`. `None` and `""` differ.

**`repair_events(source_rows, lsn) -> list[dict]`**: the events that make `reconcile` empty when
applied: an `r` event for every missing or changed id, by id, with `after` holding exactly the
replica's columns, then a `d` event for every extra id, by id. Every event carries the `lsn`
given. Nothing to repair means an empty list.

`Diff` is a frozen dataclass declared like `Applied`, with the three fields in that order.

> [!TIP]
> Give the repair an LSN above what the stream has delivered, or stage 1's rule skips it. That
> rule also protects you the other way: a repair computed from a stale read of the source never
> overwrites a newer change.
