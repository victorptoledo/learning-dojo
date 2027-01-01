# Resilient Client (Go)

## 1. `RetryPolicy{MaxAttempts, InitialDelay, Multiplier, MaxDelay}`

`DelayBefore(attempt)` is the wait before attempt number `attempt` (attempt 1 never waits): the
initial delay × multiplier^(attempt - 2), capped at the maximum delay. With 100 ms, ×2, max 500
ms: attempt 2 → 100 ms, 3 → 200 ms, 4 → 400 ms, 5 and later → 500 ms.

## 2. `NewCircuitBreaker(failureThreshold, openDuration, now)`

```text
CLOSED ──(failureThreshold consecutive failures)──▶ OPEN ──(openDuration passes)──▶ HALF_OPEN
   ▲                                                   ▲                                │
   └──────────────(trial call succeeds)────────────────┼────────(trial call fails)──────┘
```

- `Call(action)`, where the action returns an error: in **CLOSED** run it; a success resets the
  failure count, a failure counts one (any error) and is returned again; reaching the threshold
  **opens** the circuit.
- In **OPEN**, return `ErrCircuitOpen` **without calling** the action.
- Once the open duration has passed since it opened, the state is **HALF_OPEN**: the next call
  is a trial; success → CLOSED (count reset), failure → OPEN again (the timer restarts).
- Calls **overlap**: do not hold the mutex while the action runs, or one slow call would stop
  all the others. But only **one** trial runs at a time: until it ends, every other call is
  refused as in OPEN.
- `State()` is the current state, taking the clock into account.

## 3. `NewResilientClient(retry, breaker, sleep)`

`Execute(ctx, call)` runs the call **through the breaker**, up to the maximum number of
attempts:

- an error that wraps `ErrTransient` is retried after
  `sleep(ctx, retry.DelayBefore(nextAttempt))`; an error of `sleep` means that the context is
  done, and ends the call;
- any other error (a bug, a `400`), **including an open circuit**, ends it at once, without
  retrying: retrying a request that is wrong, or a circuit that is open, only adds load;
- after the last attempt, the last transient error is returned.

> Tip: remember when the circuit opened and compare it with the clock. Guard the fields with a
> `sync.Mutex`, in two short steps: one before the action and one after it. Real retry
> libraries also add **jitter** (a random part) to the delays so many clients do not retry in
> lockstep.
