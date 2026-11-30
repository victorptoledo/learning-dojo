The source groups changes in transactions, and a report must never see half of one. The stream
now carries markers, and changes may name their transaction:

```json
{"lsn": 10, "op": "begin", "tx": 7}
{"lsn": 11, "op": "u", "tx": 7, "key": {"id": 1}, "after": {"name": "Ana"}}
{"lsn": 12, "op": "commit", "tx": 7}
```

| Event | Effect |
|---|---|
| `begin` | opens transaction `tx` |
| a change with `tx` | held until that transaction ends |
| `commit` | applies the held changes, in order, with stage 1's rules (each one counts as applied or skipped now) |
| `rollback` | forgets the held changes |
| a change without `tx` | applied at once, as in stage 1 |

Transactions may interleave and may span batches. Open transactions live in memory: after a
restart they are gone, and the consumer resumes from the checkpoint.

**`checkpoint() -> int`**: every event up to this LSN is done with, so a restarted consumer
asks the source for the events after it. After each batch it is the highest LSN seen so far,
unless a transaction is still open: then it is the `begin` LSN of the oldest open one, minus 1.
An old batch delivered again does not move it back; it is `0` for a new replica and is
stored in the database with the batch.

New problems (same `event N: ...` format, and a rejected batch leaves the open transactions as
they were):

| Problem | Text |
|---|---|
| a marker with no `tx` | `begin without tx` (or `commit`, `rollback`) |
| `begin` of a transaction already open | `transaction 7 already begun` |
| `commit`, `rollback` or a change of a transaction that is not open | `transaction 7 not begun` |

> [!TIP]
> Resuming from the checkpoint delivers some events a second time. Stage 1's "newest LSN wins"
> is what makes that safe.
