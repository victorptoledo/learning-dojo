# Fenced Lease (TypeScript)

Two classes: `LeaseManager` (the lock service) and `FencedStore` (the resource it protects).
The interface `Lease` (`{ owner, token, expiresAt }`) is given.

## `new LeaseManager(leaseDuration, now)`

`leaseDuration` is in milliseconds and `now` is a function that returns the time in
milliseconds. A zero or negative duration throws `RangeError`. A lease is **expired from its
`expiresAt` on** (at exactly `expiresAt` it is gone).

| Method | Behaviour |
| --- | --- |
| `tryAcquire(owner)` | if there is no live lease, a new lease that expires at `now + duration`, with the **next token** (1, 2, 3, ...); if any live lease exists, even the caller's own, `undefined` |
| `renew(lease)` | if `lease` is the live lease (same token, not expired, not released), a lease with the **same token** that expires at `now + duration`; otherwise `undefined` |
| `release(lease)` | if `lease` is the live lease, ends it and returns `true` (someone else may acquire at once); otherwise `false` and nothing changes |
| `current()` | the live lease, or `undefined` |
| `isSafeToAct(lease, margin)` | `true` only if `lease` is the live lease **and** `now` is before `expiresAt − margin` |

Tokens never repeat and never go down, whatever happens. Every method is synchronous on
purpose: Node.js runs your code on one thread, so without an `await` nothing can happen between
checking for a live lease and creating the next one.

## `FencedStore`

| Method | Behaviour |
| --- | --- |
| `write(key, value, token)` | if `token` is lower than the highest token seen, throw `StaleTokenError` and change nothing; otherwise store and remember the token |
| `read(key)` | the stored value, or `undefined` |
| `highestToken()` | the highest token seen (0 before any write) |

The same token may write many times (the holder does many writes during its lease).

## The accident the tests replay

```text
A acquires token 1 ... A pauses for 15 s (the lease lasts 10 s)
B acquires token 2 and writes "B"
A wakes up and writes "A" with token 1  → StaleTokenError; the store still says "B"
```

> Tip: keep the live lease in a field (set it to `undefined` on release) and the last token in
> another. "Is this the live lease?" means: there is one, it has the same token, and `now()` is
> before its `expiresAt`.
