# Resilient Client (TypeScript)

## 1. `new RetryPolicy({ maxAttempts, initialDelayMs, multiplier, maxDelayMs })`

`delayBefore(attempt)` is the wait before attempt number `attempt`, in milliseconds (attempt 1
never waits): the initial delay × multiplier^(attempt - 2), capped at the maximum delay. With
100 ms, ×2, max 500 ms: attempt 2 → 100 ms, 3 → 200 ms, 4 → 400 ms, 5 and later → 500 ms.

## 2. `new CircuitBreaker(failureThreshold, openMs, now)`

```text
CLOSED ──(failureThreshold consecutive failures)──▶ OPEN ──(openDuration passes)──▶ HALF_OPEN
   ▲                                                   ▲                                │
   └──────────────(trial call succeeds)────────────────┼────────(trial call fails)──────┘
```

- `call(action)`, where the action is async: in **CLOSED** run it; a success resets the failure
  count, a failure counts one (any rejection) and is thrown again; reaching the threshold
  **opens** the circuit.
- In **OPEN**, throw a `CircuitOpenError` **without calling** the action.
- Once the open duration has passed since it opened, the state is **HALF_OPEN**: the next call
  is a trial; success → CLOSED (count reset), failure → OPEN again (the timer restarts).
- Calls **overlap**: while one waits for its answer, others start. But only **one** trial runs
  at a time: until it ends, every other call is refused as in OPEN.
- `state` is the current state, taking the clock into account.

## 3. `new ResilientClient(retry, breaker, sleep)`

`execute(call)` runs the call **through the breaker**, up to the maximum number of attempts:

- a `TransientError` is retried after `await sleep(retry.delayBefore(nextAttempt))`;
- any other error (a bug, a `400`), **including an open circuit**, ends it at once, without
  retrying: retrying a request that is wrong, or a circuit that is open, only adds load;
- after the last attempt, the last transient error is thrown.

> Tip: remember when the circuit opened and compare it with the clock. Between two `await`s
> nothing else runs, so no lock is needed. Real retry libraries also add **jitter** (a random
> part) to the delays so many clients do not retry in lockstep.
