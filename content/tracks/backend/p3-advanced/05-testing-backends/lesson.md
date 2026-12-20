# Testing Backends: Unit, Integration, Contract and Beyond

A backend is tested to answer one question before every deploy: **if I ship this, will it
break something that worked?** Different kinds of tests answer different parts of that
question at different costs. This lesson covers which tests to write, how to make them
reliable, how to test the parts that talk to databases, queues and other services, and how to
know whether your tests are any good.

## The shape of a test suite

| Kind | Exercises | Speed | Catches |
| --- | --- | --- | --- |
| **Unit** | one class or function, collaborators replaced | milliseconds | logic errors, edge cases |
| **Integration** | your code with a real database, broker or HTTP stack | seconds | SQL, mappings, transactions, serialisation, configuration |
| **Contract** | the agreement between a consumer and a provider | seconds | breaking API changes between services |
| **End-to-end** | the deployed system through its public interface | minutes | wiring, deployment, the critical journeys |
| **Non-functional** | load, soak, chaos, security | minutes to hours | performance, resilience, vulnerabilities |

The classic **test pyramid** says: many unit tests, fewer integration tests, a handful of
end-to-end tests. For backends whose main risk is the database and the HTTP contract, many
teams use a **"trophy"** or "honeycomb" instead: most tests are integration tests that start
the application with a real database, because that is where the bugs are. Either way the
principle holds: push each check down to the cheapest level that can catch the bug.

## Good tests

- **Fast and deterministic.** Control time (inject a `Clock`), randomness (a seed) and
  concurrency; never `sleep` to wait for something, poll with a timeout.
- **Independent.** Each test sets up what it needs and does not depend on order or on data left
  by another test. Use transactions that roll back, unique ids, or a fresh schema.
- **Behaviour, not implementation.** Assert on outputs and observable effects, not on which
  private method was called. A refactoring should not break tests.
- **One reason to fail**, a name that states the rule (`coupon_needs_a_subtotal_of_at_least_5000`)
  and the Arrange, Act, Assert (Given, When, Then) structure.

## Test doubles

| Double | What it does | Use it for |
| --- | --- | --- |
| Dummy | fills a parameter, never used | required arguments |
| Stub | returns canned answers | inputs from a dependency (`rates.today()` returns 1.1) |
| Spy | records how it was called | checking an outgoing call happened |
| Mock | a spy with expectations set up front (Mockito, unittest.mock) | verifying an interaction is the behaviour |
| **Fake** | a working, simplified implementation (in-memory repository, fake clock) | most collaborators; fakes keep tests readable |

Over-mocking is the most common unit-testing mistake: tests that mock everything verify the
code's structure, pass when the real collaborators would fail, and break on every refactoring.
Mock what you **do not own** at the boundary (a payment gateway client), prefer fakes for the
rest, and do not mock value objects or the database you could just run.

## Integration tests with real dependencies

An in-memory database that behaves differently from production (H2 instead of PostgreSQL)
hides exactly the bugs integration tests are for: SQL dialect, constraints, locking, JSON
columns. **Testcontainers** starts the real thing in Docker for the test run:

```java
@SpringBootTest
@Testcontainers
class OrderRepositoryIT {
    @Container
    @ServiceConnection                     // Spring Boot wires the datasource to the container
    static PostgreSQLContainer<?> db = new PostgreSQLContainer<>("postgres:19");
    ...
}
```

Test the things that only fail for real: migrations apply, unique constraints fire, optimistic
locking conflicts, a transaction rolls back, a query uses its index (check the plan for the
critical ones), messages are published after commit (and the outbox relays them).

For HTTP dependencies, run a **stub server** (WireMock, MockServer, or Spring's
`MockRestServiceServer`) that answers like the real service, including the slow and failing
answers your resilience code must handle.

## Contract tests between services

End-to-end tests across services are slow and flaky; unit tests with mocks of the other service
drift from reality. **Consumer-driven contract testing** fills the gap:

1. The **consumer** writes tests against a stub of the provider; the expectations it relies on
   (request, response shape, matching rules) are recorded as a **contract**.
2. The contract is shared (a Pact Broker, or files in a repository).
3. The **provider**'s build replays every consumer's contract against the real provider and
   fails if it broke one.

```text
consumer test ──▶ contract (GET /orders/42 → 200 {id: number, status: "PAID"|"NEW"})
                          │
provider build ◀──────────┘  replays it against the real API, fails on a breaking change
```

Pact (many languages) and Spring Cloud Contract (JVM, provider-driven or consumer-driven) are
the usual tools. Contracts check what consumers actually use, so a provider can still change
everything else freely. Schema-based checks (OpenAPI diff in CI) complement them.

## Testing asynchronous and event-driven code

- Test the handler as a plain function first (message in, effects out).
- In integration tests, publish to a real broker (Testcontainers Kafka or RabbitMQ) and **poll**
  for the effect with a timeout (Awaitility) instead of sleeping.
- Test the unhappy paths: duplicate delivery (the consumer must be idempotent), out-of-order
  messages, poison messages that go to a dead-letter queue.

## Other techniques worth knowing

- **Property-based testing** (jqwik, Hypothesis, fast-check): state a property ("decoding an
  encoded value gives the value back") and let the tool search for counterexamples.
- **Snapshot or approval testing** for large outputs, reviewed like code.
- **Load tests** (k6, Gatling, JMeter) against production-like data, with SLO-based pass
  criteria.
- **Testing in production**: canaries, synthetic checks, feature flags, as covered in delivery.

## Are the tests any good? Coverage and mutation testing

**Line coverage** tells you which lines ran, not whether any assertion would notice a wrong
result: a test without assertions gives 100 % coverage. Use it to find untested code, never as
a target.

**Mutation testing** measures what matters: a tool (PIT for Java, Stryker for JavaScript and C#,
mutmut for Python, cargo-mutants for Rust) makes small changes to the code (`>=` to `>`,
`+` to `-`, removes a call) and runs the tests against each **mutant**. A mutant that no test
detects **survived**: there is a behaviour your tests do not pin down. The usual survivors are
boundaries, the order of operations, rounding and error paths, which is where you should look
when writing tests by hand too.

## Flaky tests

A test that sometimes fails is worse than no test: people learn to rerun and ignore red builds.
Common causes: time and time zones, ordering assumptions (sets, maps, parallel tests), shared
state, real network calls, and sleeps used as synchronisation. Quarantine a flaky test at once,
fix the cause, and track flakiness as a metric.

## Summary

- Choose the cheapest level that catches the bug; for backends, integration tests with real
  dependencies carry much of the weight.
- Keep tests fast, deterministic, independent and focused on behaviour.
- Prefer fakes to mocks; mock what you do not own.
- Use Testcontainers for databases and brokers, stub servers for HTTP dependencies and contract
  tests between services.
- Judge tests by mutation testing, not coverage; fix flaky tests immediately.

## Further reading

- Martin Fowler, "The Practical Test Pyramid" (Ham Vocke): <https://martinfowler.com/articles/practical-test-pyramid.html>
- Martin Fowler, "Mocks Aren't Stubs": <https://martinfowler.com/articles/mocksArentStubs.html>
- Testcontainers: <https://testcontainers.com/>
- Pact, "Introduction to contract testing": <https://docs.pact.io/>
- PIT mutation testing: <https://pitest.org/>
- Spring Boot reference, "Testing": <https://docs.spring.io/spring-boot/reference/testing/index.html>
