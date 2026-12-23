---
from: javascript
status: draft
concept: "Running a network like software"
from_way: "Tests, a pull request, a preview deployment, and a rollback with one click."
native_way: "The same discipline for routes and rules: checks before, small steps, and a way back that does not need the network."
sensei_tip: "Pulumi and the AWS CDK let you write network infrastructure in TypeScript: then your unit tests can refuse 0.0.0.0/0 on port 22."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `cdk diff` | what will change in the network |
| feature flags | moving traffic with a cost or a weight |
| a synthetic browser test | a probe from outside |
| Lighthouse budgets in CI | limits on capacity, watched early |
