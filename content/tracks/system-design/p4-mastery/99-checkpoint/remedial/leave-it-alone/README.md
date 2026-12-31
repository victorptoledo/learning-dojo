# Leave It Alone

Practice for the *Final Exam*. The payment service is slow and ill. Your threads wait for it, and soon you are ill, too. A **circuit breaker** is the fuse in between. Write `Breaker`.

`Breaker(int calls, double failRate, Duration rest, Clock clock)`, and `<T> T call(Supplier<T> action, Supplier<T> fallback)`:

| `State` | What a call does |
| --- | --- |
| `CLOSED` | runs the action. The breaker looks at the **last `calls` results**. When there are at least that many and the part that failed is `failRate` or more, it opens |
| `OPEN` | returns the fallback at once, **without** the action, until `rest` is over |
| `HALF_OPEN` | after the rest: **one** call may try the action. If it works, the breaker closes and forgets all old results. If it fails, it opens again for a new `rest`. All other calls get the fallback while the trial is on its way |

- A failed action also returns the fallback. Only a `RuntimeException` is a failure.
- An `IllegalArgumentException` says that **the caller** made a mistake, not that the service is ill: it goes through to the caller and counts as a good result.
- `state()` shows the state. After the rest it says `HALF_OPEN`, also when nobody called yet.
- Many threads call it. Never hold a lock while the action runs, or your fuse makes everybody wait. A result that arrives when the breaker is already open changes nothing.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
