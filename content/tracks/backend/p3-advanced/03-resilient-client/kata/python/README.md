# Resilient Client (Python)

## 1. `RetryPolicy(max_attempts, initial_delay, multiplier, max_delay)`

`delay_before(attempt)` is the wait before attempt number `attempt`, in seconds (attempt 1
never waits): the initial delay × multiplier^(attempt - 2), capped at the maximum delay. With
100 ms, ×2, max 500 ms: attempt 2 → 100 ms, 3 → 200 ms, 4 → 400 ms, 5 and later → 500 ms.

## 2. `CircuitBreaker(failure_threshold, open_duration, now)`

```text
CLOSED ──(failureThreshold consecutive failures)──▶ OPEN ──(openDuration passes)──▶ HALF_OPEN
   ▲                                                   ▲                                │
   └──────────────(trial call succeeds)────────────────┼────────(trial call fails)──────┘
```

- `call(action)`: in **CLOSED** run it; a success resets the failure count, a failure counts
  one (any `Exception`) and is raised again; reaching the threshold **opens** the circuit.
- In **OPEN**, raise `CircuitOpenError` **without calling** the action.
- Once the open duration has passed since it opened, the state is **HALF_OPEN**: the next call
  is a trial; success → CLOSED (count reset), failure → OPEN again (the timer restarts).
- Calls **overlap**: do not hold the lock while the action runs, or one slow call would stop
  all the others. But only **one** trial runs at a time: until it ends, every other call is
  refused as in OPEN.
- `state` is the current state, taking the clock into account.

## 3. `ResilientClient(retry, breaker, sleep)`

`execute(call)` runs the call **through the breaker**, up to the maximum number of attempts:

- a `TransientError` is retried after `sleep(retry.delay_before(next_attempt))`;
- any other exception (a bug, a `400`), **including an open circuit**, ends it at once, without
  retrying: retrying a request that is wrong, or a circuit that is open, only adds load;
- after the last attempt, the last transient error is raised.

> Tip: remember when the circuit opened and compare it with the clock. Guard the fields with a
> `threading.Lock`, in two short steps: one before the action and one after it. Real retry
> libraries also add **jitter** (a random part) to the delays so many clients do not retry in
> lockstep.
