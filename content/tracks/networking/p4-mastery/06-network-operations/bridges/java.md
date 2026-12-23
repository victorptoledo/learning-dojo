---
from: java
status: draft
concept: "Running a network like software"
from_way: "Tests, a pull request, a pipeline, and a rollback to the previous jar."
native_way: "The same discipline for routes and rules: checks before, small steps, and a way back that does not need the network."
sensei_tip: "Flyway migrations are a good model: numbered, reviewed, and some of them cannot be undone. Know which of your network changes are like that."
---

| Java | On the network |
| --- | --- |
| JUnit over a parsed configuration | Batfish: test the network before the change |
| canary release | one device, one site, then the rest |
| Actuator `/health` | a probe: what the user sees |
| Micrometer counters against traces | SNMP counters against flow records |
