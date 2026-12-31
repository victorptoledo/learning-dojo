# The Elastic Limit

Practice for *Load-Shedding Queue*. How many requests should run at the same time? With a fixed number you are wrong on every other day. Let the server learn it as TCP does: **slowly up, quickly down** (AIMD). Write `ElasticLimit(int start, int min, int max, Duration target)`.

- `boolean tryAcquire()` is `true`, and counts one more running request, when fewer than `limit()` are running. Otherwise it is `false`: say no at once, a fast no is better than a slow yes.
- `void release(Duration took, boolean ok)` ends a request and moves the limit:
  - **bad** (`ok` is false, or it took **longer** than `target`): the limit becomes `limit * 0.7`, rounded down, but at least `min`;
  - **good**: when the server was busy, the limit goes up by one after `limit` good requests in a row. The limit is at most `max`.
- "Busy" means: when this request ended, at least **half** of the limit was running, with this one included. A quiet night proves nothing, so its good requests do not count (they also do not break the row).
- A bad request, and also a change of the limit, starts a new row.
- `int limit()` and `int running()` show the numbers.

`release` without a running request throws `IllegalStateException`. Many threads use it at once.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
