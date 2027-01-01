# Fenced Lease (Python)

Two classes: `LeaseManager` (the lock service) and `FencedStore` (the resource it protects).
`Lease(owner, token, expires_at)` is given.

## `LeaseManager(lease_duration, now)`

`lease_duration` is a `timedelta` and `now` a function that returns a `datetime`. A zero or
negative duration raises `ValueError`. A lease is **expired from its `expires_at` on** (at
exactly `expires_at` it is gone).

| Method | Behaviour |
| --- | --- |
| `try_acquire(owner)` | if there is no live lease, a new lease that expires at `now + duration`, with the **next token** (1, 2, 3, ...); if any live lease exists, even the caller's own, `None` |
| `renew(lease)` | if `lease` is the live lease (same token, not expired, not released), a lease with the **same token** that expires at `now + duration`; otherwise `None` |
| `release(lease)` | if `lease` is the live lease, ends it and returns `True` (someone else may acquire at once); otherwise `False` and nothing changes |
| `current()` | the live lease, or `None` |
| `is_safe_to_act(lease, margin)` | `True` only if `lease` is the live lease **and** `now` is before `expires_at − margin` |

Tokens never repeat and never go down, whatever happens. Every method is **thread-safe**: 16
threads calling `try_acquire` at once give exactly one lease.

## `FencedStore`

| Method | Behaviour |
| --- | --- |
| `write(key, value, token)` | if `token` is lower than the highest token seen, raise `StaleTokenError` and change nothing; otherwise store and remember the token |
| `read(key)` | the stored value, or `None` |
| `highest_token()` | the highest token seen (0 before any write) |

The same token may write many times (the holder does many writes during its lease).

## The accident the tests replay

```text
A acquires token 1 ... A pauses for 15 s (the lease lasts 10 s)
B acquires token 2 and writes "B"
A wakes up and writes "A" with token 1  → StaleTokenError; the store still says "B"
```

> Tip: keep the live lease in an attribute (set it to `None` on release) and the last token in
> another. "Is this the live lease?" means: there is one, it has the same token, and `now()` is
> before its `expires_at`. Do the work of every public method inside `with self._lock:`, and
> mind that a `threading.Lock` cannot be taken twice by the same thread.
