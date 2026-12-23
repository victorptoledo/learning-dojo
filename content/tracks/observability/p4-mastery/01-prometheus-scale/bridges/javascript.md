---
from: javascript
status: draft
concept: "Grow a metrics system"
from_way: "PM2 cluster mode: several processes, one port."
native_way: "Several servers, each with its own targets, and one place to query."
sensei_tip: "With PM2 cluster or several pods, each process has its own counters. Scrape each one, never through the load balancer."
---

| JavaScript world | Prometheus at scale |
| --- | --- |
| PM2 cluster | shards |
| sticky sessions | one replica per user of the graphs |
| message queue | remote write queue |
| CDN edge | agent in each site |
