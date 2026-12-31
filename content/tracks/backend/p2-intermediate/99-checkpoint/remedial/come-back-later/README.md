# Come Back Later

Practice for *Checkpoint 2*. A worker takes a job from the queue and dies. If the queue has already deleted the job, it is lost. So a good queue only **hides** it: when the worker does not say "done" in time, the job is there again. Write `JobQueue(Duration hidden, int tries, Clock clock)`.

| Method | What it does |
| --- | --- |
| `void send(String body)` | adds a job at the end |
| `Optional<Job> receive()` | gives the **oldest visible** job (in the order of `send`) and hides it for `hidden`. A `Job` has `body`, `attempt` (1 for the first time) and a `receipt`, a text that is new for every delivery |
| `boolean done(String receipt)` | deletes the job. `false` when this receipt is not good any more |
| `boolean extend(String receipt, Duration more)` | "I am still working": hides the job for `more` from now on. `false` like above |
| `boolean giveUp(String receipt)` | makes the job visible at once. `false` like above |
| `List<String> dead()` | the bodies of the jobs that failed too often, the first one first |

- A receipt is good until the time of the job is over (exactly then it is over), or until `done` or `giveUp`. This is important: the old worker wakes up after a long break and says "done", but somebody else is working on the job already.
- A job that was delivered `tries` times and becomes visible again is not delivered any more. It goes to `dead()`: one bad job must not keep the workers busy forever. That happens at the time when the job would be visible again, also when nobody calls `receive`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
