# Quorum Store (Python)

`QuorumStore` coordinates `N` replicas (`Replica`, given). A replica stores, per key, a
`Versioned(value, version)` and keeps only the **highest** version it has been sent; a replica
that is down raises `ReplicaDownError` on every call.

## `QuorumStore(replicas, w, r)`

- At least one replica, and `1 ≤ w ≤ N`, `1 ≤ r ≤ N`; otherwise `ValueError`.
- `overlapping()` is `True` when `w + r > N`.

## `put(key, value)` → the version written

- The coordinator numbers writes: 1, 2, 3, ... (one counter for the whole store, also for
  writes that fail).
- Send the `Versioned` to **every** replica; count those that did not raise.
- Fewer than `w` acknowledgements: raise `QuorumNotReachedError`. The copies that did land
  **stay** (this is how real quorum stores behave: a failed write is not rolled back).

## `get(key)` → the value, or `None`

- Ask the replicas **in list order**, skipping those that are down, until `r` of them have
  answered (an answer may be "no value"). Do not ask more replicas than needed.
- Fewer than `r` answers: raise `QuorumNotReachedError`.
- Return the value of the **highest version** among the answers (`None` if none had the key).
- **Read repair**: send that newest `Versioned` to every replica **that answered** with an
  older version or with nothing. Count each repair write in `read_repairs()`. A replica that
  goes down during repair is simply skipped.

## What the tests show

With `N = 3, W = 2, R = 2`, a write made while replica 0 is down is still read after replica 0
comes back and replica 1 goes down, because the two sets overlap in replica 2, and replica 0 is
repaired by that read. With `W = 1, R = 1` the same dance can return an old value.

> Tip: call `replica.write(key, versioned)` and `replica.read(key)` inside a `try` with
> `except ReplicaDownError`. For the read, keep a list of `(replica, versioned or None)`
> answers, then pick the newest with `max(..., key=lambda v: v.version, default=None)`.
