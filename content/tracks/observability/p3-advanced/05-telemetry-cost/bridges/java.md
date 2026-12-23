---
from: java
status: draft
concept: "Spend telemetry on answers"
from_way: "log4j2.xml at DEBUG, a rolling file of 100 MB and a cron that deletes old ones."
native_way: "Volume is a design choice: levels, wide events, retention by class, and tags with few values."
sensei_tip: "A MeterFilter can deny a metric or replace a tag before it exists. It is the cheapest place to cut."
---

| Java world | Telemetry cost |
| --- | --- |
| RollingFileAppender | retention |
| MeterFilter.deny | drop at the source |
| BurstFilter | log sampling |
| heap dump analyser | TSDB status |
