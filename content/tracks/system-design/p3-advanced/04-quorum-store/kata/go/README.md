# Quorum Store (Go)

`Store` (package `quorum`) coordinates `N` replicas (`Replica`, given). A replica stores, per
key, a `Versioned{Value, Version}` and keeps only the **highest** version it has been sent; a
replica that is down returns `ErrReplicaDown` on every call.

## `NewStore(replicas []*Replica, w, r int) (*Store, error)`

- At least one replica, and `1 ≤ w ≤ N`, `1 ≤ r ≤ N`; otherwise it returns an error.
- `Overlapping()` is `true` when `w + r > N`.

## `Put(key, value)` → the version written

- The coordinator numbers writes: 1, 2, 3, ... (one counter for the whole store, also for
  writes that fail).
- Send the `Versioned` to **every** replica; count those that returned no error.
- Fewer than `w` acknowledgements: return an error that wraps `ErrQuorumNotReached`. The copies
  that did land **stay** (this is how real quorum stores behave: a failed write is not rolled
  back).

## `Get(key)` → `(value string, found bool, err error)`

- Ask the replicas **in list order**, skipping those that are down, until `r` of them have
  answered (an answer may be "no value"). Do not ask more replicas than needed.
- Fewer than `r` answers: return an error that wraps `ErrQuorumNotReached`.
- Return the value of the **highest version** among the answers (`found` is `false` if none had
  the key).
- **Read repair**: send that newest `Versioned` to every replica **that answered** with an
  older version or with nothing. Count each repair write in `ReadRepairs()`. A replica that
  goes down during repair is simply skipped.

## What the tests show

With `N = 3, W = 2, R = 2`, a write made while replica 0 is down is still read after replica 0
comes back and replica 1 goes down, because the two sets overlap in replica 2, and replica 0 is
repaired by that read. With `W = 1, R = 1` the same dance can return an old value.

> Tip: `replica.Write(key, versioned)` returns an error and `replica.Read(key)` returns
> `(Versioned, bool, error)`. For the read, keep a slice of answers (the replica and what it
> said) and remember the newest as you go. The zero `Versioned` has version 0, older than any
> real one, so "nothing" and "older" are the same comparison.
