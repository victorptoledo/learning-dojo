# Countdown

Practice for *Job Queue*. A smaller emitter. Write the class `Countdown` in `countdown.ts`. Its events are typed by
`CountdownEvents`:

| Event | Argument | When |
| --- | --- | --- |
| `tick` | the seconds left | at once after the start with `from`, and then after every `stepMs`: `from - 1`, ..., `1` |
| `done` | none | one step after the tick `1` |
| `stopped` | the seconds left | `stop()` was called while it was running |

| Member | Does |
| --- | --- |
| `new Countdown(from, stepMs = 1000)` | throws a `RangeError` when `from` is not a whole number of at least 1 |
| `start()` | starts and returns `this`. The first `tick` must come **after** `start()` returns, so a listener added right behind it still sees it. A second call throws `new Error("already started")` |
| `stop()` | ends it: no more `tick` and no `done`. Before the start or after the end it does nothing |

And one function:

- `finished(countdown)` returns a promise that resolves with `"done"` or `"stopped"`, whichever comes first, and leaves no
  listener behind. `once` from `node:events` takes an `AbortSignal`; two plain `.once(...)` calls also work if you remove
  the other one.

`setImmediate` or `queueMicrotask` moves the first tick behind the current code. Clear your timer in `stop()`, because a
forgotten timer keeps the process alive.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
