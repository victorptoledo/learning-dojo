A fixed capacity is a guess. When the database slows down, the same number of requests in
flight means longer queues; the service should take in fewer. Make the limit adapt, the way
TCP adapts its window (additive increase, multiplicative decrease).

- Add `limit()`: it starts at `capacity` and is what stage 2's checks now compare with
  (`at capacity`, the 80% and the 50%).
- Add `record(latency, ok)` to `Permit`: it closes the permit like `close()` and reports how the
  request went. On a permit already closed it does nothing at all.

| Report | Effect on the limit |
|---|---|
| `ok` is false, or the latency is over 250 ms (`TARGET_LATENCY`) | halved (integer division), never below 1, at most once per second (`COOLDOWN`, from the last halving); the count of good requests starts again from 0 |
| a good request | counted; when the count reaches the current limit, the limit grows by 1, never above `capacity`, and the count starts again |

`close()` without a report changes nothing. Permits already inside when the limit drops stay
inside; only new requests are refused.

> [!TIP]
> The cooldown matters: when the database stalls, every request in flight comes back slow at
> once, and halving for each of them would take the limit to 1 in a few milliseconds.
