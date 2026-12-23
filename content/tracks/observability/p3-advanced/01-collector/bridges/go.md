---
from: go
status: draft
concept: "A pipeline between apps and backends"
from_way: "A goroutine reads a channel and posts batches to a vendor."
native_way: "That is the exporter's queue, already written, with retries, batching and disk."
sensei_tip: "The Collector is a Go program, and you can build your own with only the components you use (ocb). It is smaller and has less to patch."
---

| Go world | The Collector |
| --- | --- |
| buffered channel | sending_queue |
| select with default: drop | full queue drops data |
| http middleware | processor |
| go.mod | builder manifest |
