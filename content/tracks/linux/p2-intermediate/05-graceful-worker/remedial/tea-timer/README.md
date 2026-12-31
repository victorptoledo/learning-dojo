# Tea Timer

Practice for *Graceful Worker*. Write `timer.sh TICKS STATE`. It counts `TICKS` ticks, and `STATE` is a file that
exists **only while the timer runs**.

1. At the start, write the process id (`$$`) to `STATE`.
2. For each tick, sleep `TICK` seconds (an environment variable, `1` by default; the tests use `0.1`) and then
   print `tick N`, from 1.
3. After the last tick, print `tea is ready` and exit `0`.

Signals:

- `SIGUSR1`: print `left: N`, the ticks still to come, and go on counting.
- `SIGTERM` or `SIGINT`: print `cancelled` and exit `130`. No more ticks.

However the timer ends, `STATE` is gone afterwards.

When `TICKS` is not a whole number of at least 1, or there are not exactly two arguments, print
`usage: timer.sh TICKS STATE` on stderr and exit `2`, without a state file.

> [!TIP]
> Bash runs a trap only when the current command ends, so a long `sleep` delays it. `sleep "$tick" & wait "$!"`
> returns at once when a signal comes, with a status above 128; for `SIGUSR1`, wait again until the sleep is
> over (`while kill -0 "$pid"` ... `wait "$pid"`). `trap 'rm -f "$state"' EXIT` cleans up on every way out.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
