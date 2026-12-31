# The Error Budget

Practice for *Checkpoint 3*. Nobody is up 100 % of the time. A team promises 99.9 % and gets something for it: 0.1 % of all requests may fail. This is the **error budget**. It answers the oldest fight between developers and operations: may we release today? Write `Slo(double target, int days)`. The target is a part, such as `0.999`, and
`days` is the length of the window, such as 30.

A `Count` has `total` and `bad` requests.

| Method | Returns |
| --- | --- |
| `allowed(long total)` | how many of these requests may be bad: rounded **down** |
| `left(Count month)` | the part of the budget that is left: `1.0` is all of it, `0.0` nothing, and below zero you broke the promise. Without requests: `1.0` |
| `burnRate(Count count)` | how fast the budget burns: the part of bad requests divided by the part that is allowed. `1.0` uses it up exactly at the end of the window. Without requests: `0.0` |
| `daysUntilEmpty(double burnRate)` | with a full budget. Infinite for `0` |

**`Alarm alarm(Function<Duration, Count> last)`** decides if somebody must wake up. `last.apply(Duration.ofHours(1))` gives the count of the last hour. For each rule, **both** windows must burn at least so fast:

| Alarm | Rate | Long window | Short window |
| --- | --- | --- | --- |
| `PAGE` | 14.4 | 1 hour | 5 minutes |
| `PAGE` | 6 | 6 hours | 30 minutes |
| `TICKET` | 1 | 3 days | 6 hours |

Otherwise it is `NONE`. The long window says that it is serious, and the short one that it is **still** happening: without it, the phone rings for an hour after the repair.

Calculations with `0.999` are never exact. Allow a tiny difference of `1e-9`, so that 14.4 is 14.4 and 1,000 requests with 99.9 % allow 1 bad one, not 0.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
