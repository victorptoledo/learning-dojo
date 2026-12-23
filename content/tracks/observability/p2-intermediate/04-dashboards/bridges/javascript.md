---
from: javascript
status: draft
concept: "Dashboards that answer a question"
from_way: "You build an admin page with a chart library and as many widgets as fit."
native_way: "You describe panels as data: type, query, unit, position. Grafana draws them."
sensei_tip: "Treat it like a page for users: what should they notice in the first three seconds? Put that at the top left."
---

| JavaScript world | Dashboards |
| --- | --- |
| a component per chart | panel JSON |
| CSS grid | gridPos |
| a select in the header | dashboard variable |
| URL parameters | links that keep time and variables |
