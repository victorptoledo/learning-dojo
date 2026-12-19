# Sidequest: Database on call

You are on call this week for a SaaS product's PostgreSQL. Four tickets, four stages: an event
log too big to clean up, months of data that must go, standbys that fell behind last night,
and a server close to its connection limit.

Each stage gives you the data in `fixture/` (generated the same way on every check, or saved
from the server's statistics views by the monitoring agent) and asks for SQL files at the top
of the folder:

| Stage | Files |
| --- | --- |
| Partition a live table | `partitions.sql` (statements and a function) |
| Retention by partition | `retention.sql`, `tenant_index.sql` |
| Read the replicas | `replica_status.sql`, `lag_history.sql` (one query each) |
| Connections and pools | `idle_in_transaction.sql`, `pool_sizing.sql`, `connection_budget.sql` |

- The checks run on PostgreSQL 17. Every test runs in a transaction that is rolled back, so
  your statements run on a fresh copy of the data each time; a statement file must not contain
  `BEGIN` or `COMMIT`.
- `play` opens `psql` on the kata's data to try things out.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
