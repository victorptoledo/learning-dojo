# Sidequest: CDC replica

Log-based change data capture turns every insert, update and delete of a database into an
event. Getting the events is the easy half; applying them is where replicas drift: a
redelivered batch applied twice, an old update that resurrects a deleted row, half a
transaction visible to a report, a column the source added overnight. You write `cdc.py`, a
consumer that keeps a SQLite replica of a `customers` table, in four stages:

1. **Changes:** create, read, update and delete events applied by key, where the event with
   the higher LSN always wins, deletes are remembered, and a batch is all or nothing.
2. **Transactions:** changes held until their transaction commits, and a checkpoint that tells
   a restarted consumer where to resume.
3. **Schema changes:** events that add columns, in stream order, kept across restarts.
4. **Reconciliation:** compare the replica with rows read from the source and produce the
   events that repair it.

How it is checked:

- `Replica(db_path)` opens or creates the replica; the tests read `customers` through their
  own SQLite connection, so they see only what you committed.
- Events are dicts as a JSON decoder returns them (the formats are in each stage). Invalid
  batches are a `ValueError` whose message the tests compare.
- Standard library only (`sqlite3`). `tests/` is yours too.

When you are done, `[A]` copies a review prompt: ask an AI what changes when the replica is a
warehouse table loaded every five minutes instead of row by row.
