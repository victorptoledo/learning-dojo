---
from: javascript
status: draft
concept: "Testing a backend"
from_way: "Jest or Vitest with jest.mock for modules and an in-memory SQLite or a mocked ORM."
native_way: "Fakes for unit tests, Testcontainers for real databases and brokers, contract tests with Pact, and Stryker to judge the suite."
sensei_tip: "Node's built-in node:test with mock.timers controls time without fake-timer libraries; Stryker reports which mutants survived per file."
---

| Node.js | Concept |
| --- | --- |
| `vi.mock`, `jest.fn()` | mocks and spies |
| an in-memory repository class | fake |
| `@testcontainers/postgresql` | integration test with a real database |
| `nock`, MSW | stub HTTP dependencies |
| `@pact-foundation/pact` | contract tests |
| Stryker | mutation testing |
| fast-check | property-based testing |
