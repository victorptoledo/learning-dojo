---
from: python
status: draft
concept: "A pipeline between apps and backends"
from_way: "logging handlers send records to files, sockets and a vendor's API."
native_way: "Handlers become exporters in another process, so a slow backend no longer slows your request."
sensei_tip: "Think of generators in a chain: receive, filter, change, send. Each one sees only what the one before let through."
---

| Python world | The Collector |
| --- | --- |
| logging.Handler | exporter |
| logging.Filter | filter processor |
| QueueHandler | sending_queue |
| dictConfig YAML | Collector YAML |
