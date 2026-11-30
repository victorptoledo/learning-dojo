# Sidequest: Overload protection

The resilient client kata protects a caller from a flaky dependency with retries and a circuit
breaker. This sidequest protects the **service itself** when too much arrives at once: a
service that accepts everything gets slow for everyone, its callers time out and retry, and
the retries finish it off. You write the pieces in four stages:

1. **Deadlines:** a time budget read from a header, handed to each downstream call with a
   margin, and passed on to the next service.
2. **Admission:** bulkheads so one slow dependency cannot take every thread, and load shedding
   that drops batch work first and critical work last.
3. **An adaptive limit:** the service's concurrency limit halves when latency or errors rise,
   at most once per second, and grows back one step at a time.
4. **A retry budget:** retries allowed only as a small share of recent traffic, and never when
   the deadline cannot fit them.

How it is checked:

- Every class takes a `Clock`, and the tests move it by hand. Refusals are a `Rejected` whose
  `reason()` is the exact text the stage names; programming mistakes (an unknown dependency, a
  zero capacity) are `IllegalArgumentException`.
- The starter of each stage declares the classes it adds and their methods.
- Plain Java 25, no libraries. `src/test` is yours.

When you are done, `[A]` copies a review prompt: ask an AI how these pieces would map to an
HTTP service (which status and headers for each refusal) and what a load test should show.
