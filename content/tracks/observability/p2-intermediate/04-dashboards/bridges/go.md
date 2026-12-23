---
from: go
status: draft
concept: "Dashboards that answer a question"
from_way: "You curl /metrics and grep, or watch the numbers in a terminal."
native_way: "The same queries live in panels, in an order that matches how you investigate."
sensei_tip: "Write down the PromQL you typed in the last incident. Those five queries are the dashboard."
---

| Go world | Dashboards |
| --- | --- |
| curl | grep | panel query |
| a text table | table panel |
| struct to JSON | dashboard as code |
| a deploy script's log | annotation |
