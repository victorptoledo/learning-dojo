# One Worker, One Answer

Practice for *Worker Pool*. No pool: one worker per question, which is fine when questions are rare. Counting the steps of
the Collatz rule for many numbers keeps a CPU busy: from `n`, go to `n / 2` when it is even and to `3 * n + 1` when it is
odd, until you reach 1. From 6: `6 3 10 5 16 8 4 2 1`, which is 8 steps.

**`collatz-worker.ts`**

- export `longest(below)`: the number from 1 to `below - 1` with the most steps, as `{ start, steps }`. On a tie, the smallest
  one. A simple loop is fast enough;
- in a worker, read `workerData` (`{ below }`), and post the result with `parentPort?.postMessage(...)`. When `below` is less
  than 2, throw `new RangeError("below must be at least 2")`, also from `longest`.

The tests import `longest` on the main thread as well. Use `isMainThread` or `parentPort` to run the second part only in a
worker.

**`ask.ts`**: `longestInWorker(below, timeoutMs = 10_000, file = WORKER_FILE)` starts a worker from `file` with that
`workerData` and returns a promise:

| What happens | The promise |
| --- | --- |
| the worker posts a message | resolves with it |
| it throws (the `"error"` event) | rejects with that error |
| it ends without an answer (`"exit"`) | rejects with `new Error("worker exited with code <code>")` |
| nothing happens for `timeoutMs` | rejects with `new Error("timed out after <ms> ms")`, and the worker is terminated |

Clear the timer at the end. `exit` also comes after a good answer; a promise that is already settled ignores it.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
