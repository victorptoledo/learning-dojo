# Fenced Lease (Go)

Two types in the package `lease`: `Manager` (the lock service) and `FencedStore` (the resource
it protects). `Lease{Owner, Token, ExpiresAt}` is given.

## `NewManager(leaseDuration, now) (*Manager, error)`

`now` is a `func() time.Time`. A zero or negative duration returns an error. A lease is
**expired from its `ExpiresAt` on** (at exactly `ExpiresAt` it is gone).

| Method | Behaviour |
| --- | --- |
| `TryAcquire(owner)` | if there is no live lease, a new lease that expires at `now + duration`, with the **next token** (1, 2, 3, ...); if any live lease exists, even the caller's own, `false`. The result is `(Lease, bool)` |
| `Renew(lease)` | if `lease` is the live lease (same token, not expired, not released), a lease with the **same token** that expires at `now + duration`; otherwise `false`. The result is `(Lease, bool)` |
| `Release(lease)` | if `lease` is the live lease, ends it and returns `true` (someone else may acquire at once); otherwise `false` and nothing changes |
| `Current()` | the live lease and `true`, or `false` when there is none |
| `IsSafeToAct(lease, margin)` | `true` only if `lease` is the live lease **and** `now` is before `ExpiresAt − margin` |

Tokens never repeat and never go down, whatever happens. Every method is **safe for concurrent
use**: 16 goroutines calling `TryAcquire` at once give exactly one lease.

## `FencedStore`

| Method | Behaviour |
| --- | --- |
| `Write(key, value, token)` | if `token` is lower than the highest token seen, return `ErrStaleToken` and change nothing; otherwise store and remember the token |
| `Read(key)` | the stored value and `true`, or `false` when there is none |
| `HighestToken()` | the highest token seen (0 before any write) |

The same token may write many times (the holder does many writes during its lease).

## The accident the tests replay

```text
A acquires token 1 ... A pauses for 15 s (the lease lasts 10 s)
B acquires token 2 and writes "B"
A wakes up and writes "A" with token 1  → ErrStaleToken; the store still says "B"
```

> Tip: keep the live lease in a field (set it to `Lease{}` on release) and the last token in
> another. "Is this the live lease?" means: it has the same token, and `now()` is before its
> `ExpiresAt`; the zero `Lease` expired long ago, so it needs no special case. Take one
> `sync.Mutex` at the start of every exported method and `defer` the unlock.
