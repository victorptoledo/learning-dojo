Write `AdmissionControl` (its starter, `Permit` and `Priority` are added for you). Each request
asks for a `Permit` before it calls a dependency and closes it when done (`try`-with-resources).

`enter(dependency, priority)` decides in this order:

| Check | Answer |
|---|---|
| the dependency has no bulkhead | `IllegalArgumentException` |
| `CRITICAL` and the service has `capacity` requests in flight | `Rejected`: `at capacity` |
| `NORMAL` and the service has 80% of `capacity` or more in flight | `Rejected`: `shed NORMAL` |
| `BATCH` and the service has 50% of `capacity` or more in flight | `Rejected`: `shed BATCH` |
| the dependency has its bulkhead's number in flight | `Rejected`: `bulkhead full: DEPENDENCY` |
| otherwise | a permit, holding one place in the service and one in the bulkhead |

`enter(dependency)` is `NORMAL`. Compare with integers (`inFlight * 10 >= capacity * 8`): no
rounding. A refused request takes no place. `close()` gives both places back, once, however
often it is called. `inFlight()` and `inFlight(dependency)` count the open permits.

A capacity or a bulkhead below 1 is an `IllegalArgumentException` from the constructor. The
tests call `enter` and `close` from many threads at once.

> [!TIP]
> The permit is a small inner class with a `closed` flag; check and set it while holding the
> same lock as `enter`.
