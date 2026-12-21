The server is at 87 of its 97 client connections, and the web team wants to double its
instances. `fixture/03_activity.sql` holds `pg_stat_activity` sampled every 10 seconds for ten
minutes (`activity_samples`) and three settings (`server_settings`). Most of those connections do
nothing: a pool such as PgBouncer in transaction mode could serve them with far fewer.

`idle_in_transaction.sql`: at the last sample, the sessions `idle in transaction` for more than a
minute (since `state_change`): `pid`, `application_name`, `idle_seconds`, `transaction_seconds`
(since `xact_start`), both as whole seconds, and `query`; the oldest transaction first. They hold
locks and keep vacuum from cleaning up while doing nothing; `idle_in_transaction_session_timeout`
exists for them.

`pool_sizing.sql`: per application, in name order: `peak_connections` (the most sessions it had
open at one sample), `peak_busy` and `p95_busy` (sessions not `idle`: a session idle in a
transaction still holds its server connection), and `pool_size`, `greatest(2, ceil(p95_busy * 1.25))`.
The 95th percentile is `percentile_disc(0.95)` over **every sample**: a sample where the
application had no session at all counts as 0, so build the full grid of applications and
samples before counting.

`connection_budget.sql`: one row: `available` (`max_connections` minus
`superuser_reserved_connections` and `reserved_connections`, the slots kept since PostgreSQL 16
for roles with `pg_use_reserved_connections`, such as a monitoring agent), `peak_today` (the
most sessions at one sample), `with_pools` (the sum of the pool sizes) and `fits` (whether the
pools fit in what is available).
