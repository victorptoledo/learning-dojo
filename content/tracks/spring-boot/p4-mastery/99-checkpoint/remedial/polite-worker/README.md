# The Polite Worker

Practice for the *Final Exam*. An application sends letters in the background. On every deploy the platform stops the old copy, and the letter that was being sent is lost, because the thread was simply cut off. Write **`LetterWorker`**, a
`SmartLifecycle` bean, so that Spring starts and stops it in the right order. `Outbox` (a queue) and `Printer` are done.

| Method | What it does |
| --- | --- |
| `start()` | starts **one** thread with the name `letter-worker`. It takes letters from the outbox (`poll` waits up to 100 ms) and gives each one to the printer |
| `stop()` | asks the loop to end and waits for the thread, up to **5 seconds**. The letter in the printer is finished; letters still in the outbox stay there |
| `isRunning()` | `true` after `start()` and `false` after `stop()` |
| `lastError()` | the message of the last letter that failed, or `null` when the last letter was fine |

- A second `start()` does not make a second thread, and `stop()` works on a worker that never started. A stopped worker can start again.
- A printer that throws must not end the thread: remember the message and go on with the next letter.
- Do not interrupt the thread in `stop()`: that would break the letter in the printer. A `volatile boolean` is enough to end the loop.

**`LetterHealth`**, a `HealthIndicator` (`org.springframework.boot.health.contributor`): `UP` with the detail `waiting` (the size of the outbox), or `DOWN` with the detail `error` as well when the worker is not running
(`"stopped"`) or the last letter failed (its message).

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
