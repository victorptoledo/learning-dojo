---
from: java
status: draft
concept: "Grow a metrics system"
from_way: "One big application server, then a cluster with session replication."
native_way: "Two servers that share nothing, and a query layer above them."
sensei_tip: "No replication protocol means no replication bugs. The price is two copies that differ slightly."
---

| Java world | Prometheus at scale |
| --- | --- |
| active-active nodes | a Prometheus pair |
| idempotent consumer | Alertmanager deduplication |
| sharding by key | hashmod on targets |
| JMX of every JVM | ServiceMonitor |
