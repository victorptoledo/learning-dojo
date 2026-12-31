# Weather Race

Practice for *Parallel Fetch with Context*. A `Station` is a function that asks one weather station
for a temperature. It respects its context: it returns `ctx.Err()` as soon as `ctx` is done. Write
three functions in `weather.go`. The tests use a fake clock, and a test **fails if a goroutine is
still blocked** when it ends.

| Function | Does |
| --- | --- |
| `Ask(ctx, station, limit)` | Calls one station with a timeout of `limit` derived from `ctx`. An error is returned as `fmt.Errorf("ask station: %w", err)` |
| `All(ctx, stations)` | Calls every station **at once** and returns the temperatures in the order of the stations. The first failure cancels the others, and `All` returns `nil` and **that** error, not the `context canceled` of a station it stopped |
| `First(ctx, stations)` | Calls every station at once and returns the first temperature that arrives without an error, then cancels the others. When all fail, `errors.Join` of the errors; without stations, `ErrNoStations` |

`All` and `First` return only after their context is cancelled, so that no station keeps working
for nobody.

Three habits:

- `defer cancel()` right after every `context.WithTimeout` or `WithCancel`.
- `context.WithCancelCause` remembers the first error: later calls to `cancel(err)` change nothing,
  and `context.Cause(ctx)` reads it.
- A results channel with room for every goroutine (`make(chan result, len(stations))`) means that
  nobody blocks on a send after the winner is known.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
