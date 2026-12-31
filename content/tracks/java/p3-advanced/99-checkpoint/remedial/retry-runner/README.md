# Retry Runner

Practice for *Checkpoint 3*. Jobs call a printer that often fails and accepts only a few calls at a time.
`Outcome` (already written) is `Done(value, attempts)` or `GaveUp(message, attempts)`.

## 1. `RetryPolicy`: a strategy as a lambda

`delayAfter(failures)` says how long to wait after that many failures (1, 2, 3...), or
`Optional.empty()` to give up. Write the factories, each returning a lambda:

| Factory | Waits |
| --- | --- |
| `never()` | gives up after the first failure |
| `fixed(retries, delay)` | `delay` each time, at most `retries` times |
| `doubling(retries, first)` | `first`, then twice as long each time, at most `retries` times |

`fixed` and `doubling` throw `IllegalArgumentException` when `retries < 0`.

## 2. `JobRunner(policy, atOnce)`

- `atOnce` below 1 is an `IllegalArgumentException`.
- `runAll(jobs)` runs every job at the same time, each on **its own virtual thread**, and returns one
  `Outcome` per job, **in the order of the jobs**. When a job throws, it asks the policy and tries again
  after the delay. `GaveUp` has the message of the **last** exception.
- At most `atOnce` **attempts** run at the same time, counted over every `runAll` of this runner. Use a
  `Semaphore`. A job that waits for its next attempt must **not** hold a permit, and an attempt that
  throws must give its permit back.
- `attempts()` is the number of attempts so far, over all jobs. Many threads add to it: none may be
  lost.

> Tip: `Executors.newVirtualThreadPerTaskExecutor()` in try-with-resources, `acquire()` before
> `try` and `release()` in `finally`, `Thread.sleep(Duration)`, `LongAdder`,
> `first.multipliedBy(1L << (failures - 1))`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
