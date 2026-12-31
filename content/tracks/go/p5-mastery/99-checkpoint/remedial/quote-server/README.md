# Quote Server

Practice for the *Final Exam*. Write the four production parts of a very small service in
`quotes.go`. `Source` and `writeError` are given.

| Function | Does |
| --- | --- |
| `QuoteHandler(source, limit, logger)` | Calls `source` with a timeout of `limit` **derived from the request's context**. Answers 200 with `{"quote": "..."}`; **504** when the time ran out; **500** for any other error. The client never sees the real error: log it at `ERROR` with the message `source failed` and the key `error` |
| `AccessLog(logger, next)` | Calls `next`, then logs **one** `INFO` record, `request`, with `method`, `path` and `status`. A handler that never calls `WriteHeader` sent a 200 |
| `Recover(logger, next)` | A panic in `next` becomes a **500** and an `ERROR` record `panic` with the key `value` |
| `Run(ctx, ln, handler, grace)` | Serves on the listener until `ctx` ends, then calls `Shutdown` and gives the requests in flight up to `grace` to finish. Returns `nil` after a clean stop, the error of `Shutdown` when the time runs out, and the error of `Serve` at once when serving fails |

Every error answer is the JSON of `writeError`.

To log the status, wrap the `ResponseWriter`: embed it in a struct with a `status` field and write
your own `WriteHeader`.

In `Run`, `Serve` blocks, so run it in a goroutine that sends its error on a channel, and `select`
between that channel and `ctx.Done()`. `ctx` has ended when you call `Shutdown`, so give `Shutdown` a
**new** context. Set `ReadHeaderTimeout` on the server.

Tools: `context.WithTimeout`, `errors.Is(err, context.DeadlineExceeded)`, `slog.Logger`, `recover`,
`http.Server.Serve` and `Shutdown`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
