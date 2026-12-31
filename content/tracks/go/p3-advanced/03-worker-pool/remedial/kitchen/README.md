# Kitchen

Practice for *Worker Pool and Pipeline*. Write two functions in `kitchen.go`. The tests run under
the race detector and with a fake clock, and a test **fails if a goroutine is still blocked** when
it ends.

**`Cook(orders []string, cooks int, prepare func(string) string) []string`**

- `cooks` goroutines (at least 1) share the orders: never more than `cooks` calls of `prepare` at
  once, and as many as there is work for.
- `dishes[i]` is what `prepare` returned for `orders[i]`, whatever order they finish in.
- It returns when every dish is ready.

**`Merge[T any](sources ...<-chan T) <-chan T`**

- Returns a new channel at once. It receives every value of every source, in any order between
  sources.
- It is **closed** after the last source is closed. Without sources it is closed right away.

```go
kitchen.Cook([]string{"soup", "rice"}, 2, strings.ToUpper)   // [SOUP RICE]
for dish := range kitchen.Merge(grill, oven) { ... }
```

Three habits: the goroutine that sends closes; each goroutine writes only its own `dishes[i]`; and
a separate goroutine waits for the group and then closes the merged channel.

Tools: a channel of indexes, `sync.WaitGroup` and `wg.Go`, `close`, `for v := range ch`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
