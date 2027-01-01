# Load-Shedding Queue (Go)

`Queue` sits between a server's request handlers and its workers. It never grows past its
capacity, it keeps room for **critical** work, and it never hands a worker a job whose client
has already given up.

## `NewQueue(capacity, sheddableLimit int, maxWait time.Duration, now func() time.Time) (*Queue, error)`

- `capacity` at least 1, `sheddableLimit` between 0 and `capacity`, `maxWait` positive;
  otherwise it returns an error.

## `Offer(job, priority)` → `true` if queued

| Priority | Accepted when | Otherwise |
| --- | --- | --- |
| `Sheddable` | fewer than `sheddableLimit` jobs are queued (of any priority) | rejected |
| `Critical` | fewer than `capacity` jobs are queued | if a sheddable job is queued, the **newest** sheddable job is **shed** (removed) and the critical job is queued; else rejected |

## `Poll()` → `(job string, ok bool)`

- **Critical** jobs first, oldest first; then **sheddable** jobs, oldest first.
- A job is **expired** once `maxWait` has passed since it was offered (at exactly `maxWait` it
  is expired). Expired jobs are dropped, never returned.

## Expiry everywhere

Expired jobs are dropped (and counted) whenever the queue is used: at the start of `Offer`,
`Poll` and `Len`. So they free room for new work, and `Len()` counts only live jobs.

## `Stats()` → `Stats{Accepted, Rejected, Shed, Expired, Served}`

The first two count offers; `Shed` counts sheddable jobs pushed out by critical ones; `Expired`
counts jobs dropped for waiting too long; `Served` counts jobs returned by `Poll`. Every method
is **safe for concurrent use**: 1,000 concurrent offers into a queue of 100 accept exactly 100.

> Tip: two slices, one per priority, of `struct { id string; offeredAt time.Time }`. The clock
> never goes back, so the oldest job of each slice is at index 0: count the expired ones at the
> front and reslice past them. The newest sheddable job is the last element.
