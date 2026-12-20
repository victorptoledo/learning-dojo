Thirty serverless instances that each open ten connections are three hundred connections, and
PostgreSQL has a hundred. Write the pool every instance keeps, opened outside the handler so
warm instances reuse it.

**`Pool(open, { max, acquireTimeoutMs, idleMs }, now)`**. `open()` makes a connection and may
fail; `now()` is the clock. A `max` below 1 is a `RangeError`.

| Member | Does |
| --- | --- |
| `acquire()` | the most recently released idle connection; else a new one while fewer than `max` are open; else waits in line (first come, first served) and rejects with `PoolTimeout` (`no connection within 50 ms`) after `acquireTimeoutMs`, leaving the line. A failed `open` frees its slot |
| `release(connection, broken = false)` | hands it to the first caller waiting, or keeps it idle. A broken one is closed and forgotten, and if someone is waiting, a new connection is opened for them |
| `use(work)` | acquires, runs `work(connection)` and always releases. A `ConnectionError` thrown by the work marks the connection broken; any other error does not. The result and errors reach the caller |
| `evictIdle()` | closes the idle connections released `idleMs` ago or more, and returns how many |
| `stats()` | `{ open, idle, waiting }` |
| `opened` | how many connections were opened in all |

**`poolSize(databaseMax, reserved, instances)`** is how many connections each instance may keep:
the database's connections minus those `reserved` for admin tools and migrations, shared evenly,
rounded down. Fewer than one is a `RangeError` (`200 instances cannot share 90 connections`):
at that scale, put a pooler such as PgBouncer in front.

> [!NOTE]
> A pool is a queue with a timeout: when the database is slow, callers wait in line instead of
> piling more connections on it. The timeout turns a stuck page into a quick, honest error.
