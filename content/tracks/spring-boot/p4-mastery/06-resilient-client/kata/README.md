# Resilient Client

The ideas behind Spring Cloud LoadBalancer and Spring Cloud Circuit Breaker, built by hand in
plain Java so you see every decision they make for you. `ServiceInstance`, `Discovery`,
`BreakerState` and `CallNotPermittedException` are given.

## 1. `ZoneAwareBalancer(zone)`

`choose(instances)` returns an instance for the next call, or empty:

- never an unhealthy instance;
- an instance in the balancer's own **zone** when there is a healthy one; another zone only when
  none is left in its own;
- **round robin** among the candidates: the first call gets the first candidate in list order,
  the next call the second, and so on, wrapping around.

## 2. `CircuitBreaker(name, failureThreshold, openFor, clock)`

`call(supplier, fallback)` returns the supplier's value, or `fallback.apply(throwable)`:

- `CLOSED`: call the supplier. A `RuntimeException` counts as a failure and goes to the fallback.
  `failureThreshold` **consecutive** failures open the breaker; a success resets the count.
- `OPEN`: do **not** call the supplier; give the fallback a `CallNotPermittedException`.
- Once `openFor` has passed since it opened, `state()` is `HALF_OPEN` and the next call is a
  trial: success closes the breaker (count reset), failure opens it again for a full `openFor`.
- A threshold below 1 or a `openFor` that is not positive is an `IllegalArgumentException`.

## 3. `ResilientClient(discovery, balancer, failureThreshold, openFor, clock)`

`get(service, call, fallback)`:

1. asks `discovery` for the service's instances;
2. chooses one with the balancer, **skipping instances whose breaker is open**;
3. calls it through **that instance's own breaker** (`breakerFor(id)` always returns the same
   breaker for an id);
4. if the call fails, tries **one other** instance the same way (at most two calls per `get`);
5. returns `fallback` when nothing worked or there was nothing to call.

There are 2 tests in `src/test/java/dojo/ResilienceTest.java` and 12 hidden ones.
