# Load-Shedding Queue (Python)

`LoadSheddingQueue` sits between a server's request handlers and its workers. It never grows
past its capacity, it keeps room for **critical** work, and it never hands a worker a job whose
client has already given up.

## `LoadSheddingQueue(capacity: int, sheddable_limit: int, max_wait: timedelta, now: Callable[[], datetime])`

- `capacity` at least 1, `sheddable_limit` between 0 and `capacity`, `max_wait` positive;
  otherwise `ValueError`.

## `offer(job, priority)` → `True` if queued

| Priority | Accepted when | Otherwise |
| --- | --- | --- |
| `Priority.SHEDDABLE` | fewer than `sheddable_limit` jobs are queued (of any priority) | rejected |
| `Priority.CRITICAL` | fewer than `capacity` jobs are queued | if a sheddable job is queued, the **newest** sheddable job is **shed** (removed) and the critical job is queued; else rejected |

## `poll()` → the job, or `None`

- **Critical** jobs first, oldest first; then **sheddable** jobs, oldest first.
- A job is **expired** once `max_wait` has passed since it was offered (at exactly `max_wait`
  it is expired). Expired jobs are dropped, never returned.

## Expiry everywhere

Expired jobs are dropped (and counted) whenever the queue is used: at the start of `offer`,
`poll` and `size`. So they free room for new work, and `size()` counts only live jobs.

## `stats()` → `QueueStats(accepted, rejected, shed, expired, served)`

The first two count offers; `shed` counts sheddable jobs pushed out by critical ones; `expired`
counts jobs dropped for waiting too long; `served` counts jobs returned by `poll`. Every method
is **thread-safe**: 1,000 concurrent offers into a queue of 100 accept exactly 100.

> Tip: two `deque`s, one per priority, of pairs `(job, offered_at)`. The clock never goes back,
> so the oldest job of each deque is at its left end: drop expired jobs with a `while` on
> `queue[0]` and `popleft()`. The newest sheddable job is `pop()`.
