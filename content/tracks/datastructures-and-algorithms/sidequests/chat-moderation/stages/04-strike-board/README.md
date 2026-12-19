Moderators act on ranges of player ids: a raid gets ids 40,000 to 41,000 one strike each, an
appeal clears a range. Write `StrikeBoard(users)`, with ids `0` to `users - 1`, all at 0:

| Method | Does |
| --- | --- |
| `users()` | the number of users |
| `addStrikes(lo, hi, k)` | adds `k` (possibly negative) to every user in `[lo, hi)` |
| `reset(lo, hi)` | sets every user in `[lo, hi)` to 0 |
| `get(user)` | one user's strikes |
| `max(lo, hi)` | the most strikes in `[lo, hi)`; `IllegalArgumentException` for an empty range |
| `firstAtLeast(from, threshold)` | the smallest id `>= from` with at least `threshold` strikes, or -1 |

A range outside `[0, users]`, or with `lo > hi`, throws `IndexOutOfBoundsException`; an empty
range changes nothing. `users < 1` throws `IllegalArgumentException`.

**Cost.** O(log n) for each operation (`firstAtLeast` O(log² n) at worst is fine): 300,000
operations on a million users in a few seconds.

A segment tree of maximums answers `max`; updates over a range need **lazy propagation**: a
node fully inside the range takes the change and keeps it as a pending tag for its children,
pushed down only when a later operation goes below it. With two kinds of change the tags must
**compose**: a reset clears the pending add, and an add after a reset stays an add. Keep
"reset pending" and "add pending" per node and apply them in that order. `firstAtLeast`
descends: skip any node whose maximum is below the threshold.
