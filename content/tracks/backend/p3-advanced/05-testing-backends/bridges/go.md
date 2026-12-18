---
from: go
status: draft
concept: "Testing a backend"
from_way: "Table-driven tests, interfaces with hand-written fakes and httptest servers."
native_way: "The same habits at every level: integration tests on real dependencies, contracts between services and mutation testing to check the tests."
sensei_tip: "Go's culture of small interfaces and hand-written fakes is exactly the 'prefer fakes to mocks' advice; testcontainers-go and httptest cover the integration side."
---

| Go | Concept |
| --- | --- |
| table-driven tests | many boundary cases per rule |
| a struct implementing a small interface | fake |
| `httptest.NewServer` | stub HTTP dependency |
| testcontainers-go | integration test with a real database |
| pact-go | contract tests |
| go-mutesting, gremlins | mutation testing |
| `testing/synctest` | deterministic concurrent tests |
