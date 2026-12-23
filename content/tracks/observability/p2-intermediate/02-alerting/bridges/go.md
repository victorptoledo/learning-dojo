---
from: go
status: draft
concept: "Rules and routing for alerts"
from_way: "A goroutine with a ticker compares a value and sends a message."
native_way: "The rule engine is Prometheus and the switchboard is Alertmanager; both are Go programs you do not have to write."
sensei_tip: "Export a timestamp of the last success instead of a \"failed\" flag. A goroutine that died cannot set a flag."
---

| Go world | Alerting |
| --- | --- |
| time.Ticker and if | rule evaluation |
| a map of sent alerts | Alertmanager state |
| last success as a gauge | time() - x > limit |
| health endpoint | up |
