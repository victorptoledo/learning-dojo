---
from: python
status: draft
concept: "Spend telemetry on answers"
from_way: "logging.DEBUG everywhere, since disk is cheap on a laptop."
native_way: "Multiply by requests, days and replicas before you add a line or a label."
sensei_tip: "Do the sum in the REPL: 5000 * 86400 * 600 / 1e9 is 259 GB a day for one 600-byte line per request."
---

| Python world | Telemetry cost |
| --- | --- |
| len(json.dumps(event)) | bytes per event |
| functools.lru_cache size | series limit |
| logging.Filter | drop at the source |
| df.memory_usage() | TSDB status |
