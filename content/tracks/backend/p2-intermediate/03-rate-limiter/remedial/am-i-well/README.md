# Am I Well?

Practice for *Rate Limiter*. The platform asks your service two different questions, and many services give the same wrong answer to both:

- **live**: is this process broken for good? If the answer is no, it gets **restarted**.
- **ready**: can it take requests now? If the answer is no, it only gets no traffic.

If "live" asks the database, one slow database restarts all your services at once. Write `Health(int downAfter, int upAfter)`.

| Method | What it does |
| --- | --- |
| `void add(String name, Kind kind, BooleanSupplier check)` | adds a check. `LIVE` is for things that only a restart can repair, `READY` for everything else, `INFO` only shows its state. The same name twice: `IllegalArgumentException` |
| `void run()` | asks every check once. A check that throws a `RuntimeException` has failed |
| `boolean live()` | `false` when a `LIVE` check is down |
| `boolean ready()` | `false` when a `LIVE` or a `READY` check is down, after `drain()`, and before the first `run()` |
| `void drain()` | the service is about to stop: from now on it is not ready, but it stays live and finishes its work |
| `SortedMap<String, String> details()` | for each check `up`, or `down for N runs`: the number of failed runs in a row |

One lost packet must not take a server out. So a check goes **down** only after `downAfter` failures in a row, and **up** again only after `upAfter` good runs in a row. In between it keeps its state. At the start every check is up.

`details()` counts the runs in a row that failed until now. A check that is down and had some good runs since then says `down, getting better`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
