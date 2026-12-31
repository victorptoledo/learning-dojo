# Fenced Lease (C#)

Two classes: `LeaseManager` (the lock service) and `FencedStore` (the resource it protects).
The record `Lease(Owner, Token, ExpiresAt)` is given.

## `LeaseManager(TimeSpan leaseDuration, TimeProvider clock)`

A zero or negative duration throws `ArgumentException` (or a subclass). A lease is **expired
from its `ExpiresAt` on** (at exactly `ExpiresAt` it is gone).

| Method | Behaviour |
| --- | --- |
| `TryAcquire(owner)` | if there is no live lease, a new lease that expires at `now + duration`, with the **next token** (1, 2, 3, ...); if any live lease exists, even the caller's own, `null` |
| `Renew(lease)` | if `lease` is the live lease (same token, not expired, not released), a lease with the **same token** that expires at `now + duration`; otherwise `null` |
| `Release(lease)` | if `lease` is the live lease, ends it and returns `true` (someone else may acquire at once); otherwise `false` and nothing changes |
| `Current()` | the live lease, or `null` |
| `IsSafeToAct(lease, margin)` | `true` only if `lease` is the live lease **and** `now` is before `ExpiresAt − margin` |

Tokens never repeat and never go down, whatever happens. Every method is **thread-safe**: 16
threads calling `TryAcquire` at once give exactly one lease.

## `FencedStore`

| Method | Behaviour |
| --- | --- |
| `Write(key, value, token)` | if `token` is lower than the highest token seen, throw `StaleTokenException` and change nothing; otherwise store and remember the token |
| `Read(key)` | the stored value, or `null` |
| `HighestToken` | the highest token seen (0 before any write) |

The same token may write many times (the holder does many writes during its lease).

## The accident the tests replay

```text
A acquires token 1 ... A pauses for 15 s (the lease lasts 10 s)
B acquires token 2 and writes "B"
A wakes up and writes "A" with token 1  → StaleTokenException; the store still says "B"
```

> Tip: keep the live lease in a field (set it to `null` on release) and a `long lastToken`. "Is
> this the live lease?" means: there is one, it has the same token, and the clock is before its
> `ExpiresAt`. Do the work of every public method inside a `lock` on one private `Lock` object.
