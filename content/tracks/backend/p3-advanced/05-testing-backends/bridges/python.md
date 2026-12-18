---
from: python
status: draft
concept: "Testing a backend"
from_way: "pytest with unittest.mock patching everything, and a SQLite database in tests."
native_way: "Fakes and fixtures for unit tests, real PostgreSQL and brokers in containers for integration tests, contracts with other services and mutation testing."
sensei_tip: "testcontainers-python and pytest fixtures with session scope keep one PostgreSQL per test run; mutmut runs the mutants."
---

| Python | Concept |
| --- | --- |
| `unittest.mock.patch` | stub or mock (often overused) |
| a class implementing the repository with a dict | fake |
| `testcontainers.postgres.PostgresContainer` | integration test with a real database |
| `respx`, `responses` | stub HTTP dependencies |
| pact-python | contract tests |
| mutmut | mutation testing |
| Hypothesis | property-based testing |
