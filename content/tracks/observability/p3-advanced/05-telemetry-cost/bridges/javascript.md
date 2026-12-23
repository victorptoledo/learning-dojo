---
from: javascript
status: draft
concept: "Spend telemetry on answers"
from_way: "console.log stays in the code, as the bundle still works."
native_way: "Each line is paid for by every request, forever."
sensei_tip: "Think of it as bundle size: a budget in CI, a report of the largest parts, and tree-shaking what nobody imports."
---

| JavaScript world | Telemetry cost |
| --- | --- |
| bundle analyzer | TSDB status |
| size-limit in CI | series budget |
| tree-shaking | dropping unused metrics |
| console.debug in production | deleted |
