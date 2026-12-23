---
from: java
status: draft
concept: "Measure what users feel"
from_way: "You watch heap size, GC pauses and thread counts in VisualVM."
native_way: "You start from rate, errors and duration per route, and open the JVM's numbers only to explain them."
sensei_tip: "A long GC pause matters exactly as much as the slow requests it causes. Look at the requests first."
---

| Java world | Choosing measurements |
| --- | --- |
| heap and GC charts | USE, for causes |
| Micrometer http.server.requests | RED, for symptoms |
| HikariCP pending threads | saturation |
| average response time | p50 and p99 |
