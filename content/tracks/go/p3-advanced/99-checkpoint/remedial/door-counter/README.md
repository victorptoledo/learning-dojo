# Door Counter

Practice for *Checkpoint 3*. Many doors count visitors at the same time, and a report goes out at a
fixed interval. Write `door.go`. The signatures are declared; the fields of `Counter` are yours.

| Function or method | Does |
| --- | --- |
| `Start(every, report)` | Starts **one** goroutine that owns the count. Every `every` it calls `report(n)` with the visitors since the last report, and skips the call when there were none |
| `Enter(ctx) error` | Hands one visitor to that goroutine and returns `nil` once it is counted. If `ctx` ends first, returns `ctx.Err()`; after `Close`, returns `ErrClosed` |
| `Close()` | Stops the goroutine, which first reports the visitors that are left (when there are any), and waits for it. Safe to call again and from several goroutines, and it never panics while others call `Enter` |
| `Total() int64` | Every visitor counted so far; safe from any goroutine, also after `Close` |

Every visitor whose `Enter` returned `nil` is in exactly one report. `report` is called only from
the owner goroutine, so it needs no lock.

```go
c := door.Start(time.Minute, func(n int) { log.Println(n, "visitors") })
defer c.Close()
```

The plan: an **unbuffered** channel for the visitors; a `stop` channel that `Close` closes through
`sync.Once`; a `done` channel that the owner closes when it returns. Never close the visitors
channel: a send on a closed channel panics. In `Enter`, a `select` waits for whichever comes first.
Check for `Close` before that `select`, because `select` picks at random when several cases are
ready.

Tools: `time.NewTicker` with `defer ticker.Stop()`, `select`, `sync.Once`, `atomic.Int64`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
