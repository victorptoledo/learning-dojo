# Load-Shedding Queue (C#)

`LoadSheddingQueue` sits between a server's request handlers and its workers. It never grows
past its capacity, it keeps room for **critical** work, and it never hands a worker a job whose
client has already given up.

## `LoadSheddingQueue(int capacity, int sheddableLimit, TimeSpan maxWait, TimeProvider clock)`

- `capacity` at least 1, `sheddableLimit` between 0 and `capacity`, `maxWait` positive;
  otherwise `ArgumentException` (or a subclass).

## `Offer(job, priority)` → `true` if queued

| Priority | Accepted when | Otherwise |
| --- | --- | --- |
| `Priority.Sheddable` | fewer than `sheddableLimit` jobs are queued (of any priority) | rejected |
| `Priority.Critical` | fewer than `capacity` jobs are queued | if a sheddable job is queued, the **newest** sheddable job is **shed** (removed) and the critical job is queued; else rejected |

## `Poll()` → the job, or `null`

- **Critical** jobs first, oldest first; then **sheddable** jobs, oldest first.
- A job is **expired** once `maxWait` has passed since it was offered (at exactly `maxWait` it
  is expired). Expired jobs are dropped, never returned.

## Expiry everywhere

Expired jobs are dropped (and counted) whenever the queue is used: at the start of `Offer`,
`Poll` and `Count`. So they free room for new work, and `Count` counts only live jobs.

## `Stats` → `QueueStats(Accepted, Rejected, Shed, Expired, Served)`

The first two count offers; `Shed` counts sheddable jobs pushed out by critical ones; `Expired`
counts jobs dropped for waiting too long; `Served` counts jobs returned by `Poll`. Every method
is **thread-safe**: 1,000 concurrent offers into a queue of 100 accept exactly 100.

> Tip: two `LinkedList<Job>`, one per priority, with
> `record struct Job(string Id, DateTimeOffset OfferedAt)`: a `Queue<T>` cannot give up its
> newest item, a linked list can. The clock never goes back, so the oldest job is `First`: drop
> expired jobs with a `while` on it. The newest sheddable job is `Last`.
