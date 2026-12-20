---
from: java
status: draft
concept: "CI/CD for data"
from_way: "Maven builds, JUnit and Flyway migrations deployed with the application."
native_way: "The same discipline for data: compiled models, tests, contracts, state-based builds and reversible deployments."
sensei_tip: "A model contract is to a data model what a public Java API is to a library: removing a column is like removing a public method, so version it and deprecate first."
---

| Java | Data equivalent |
| --- | --- |
| `mvn verify` | `dbt build` in CI |
| incremental compilation | slim CI with `state:modified+` |
| public API compatibility checks | model contracts and breaking-change checks |
| Flyway migrations | versioned models and backfills |
| blue/green app deploys | blue/green schema swaps |
