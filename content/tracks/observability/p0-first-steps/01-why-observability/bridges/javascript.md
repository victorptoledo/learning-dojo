---
from: javascript
status: draft
concept: "Ask questions of a running system"
from_way: "You open the browser's devtools and watch the network tab and the console."
native_way: "A trace is the network tab for every service at once, recorded for requests you were not watching."
sensei_tip: "The waterfall you know from devtools reads the same way in a trace: look for the longest bar that nothing below explains."
---

| JavaScript world | Observability |
| --- | --- |
| Network waterfall | distributed trace |
| console.log(object) | structured log |
| Performance tab | profile |
| Lighthouse score | metrics and SLOs |
