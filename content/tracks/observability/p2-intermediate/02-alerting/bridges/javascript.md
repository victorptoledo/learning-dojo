---
from: javascript
status: draft
concept: "Rules and routing for alerts"
from_way: "An error handler posts each exception to a chat channel."
native_way: "Errors become a ratio, a rule judges it, and one grouped message arrives."
sensei_tip: "If the channel gets 200 messages an hour, people mute it. Grouping and a ratio turn those into one message that means something."
---

| JavaScript world | Alerting |
| --- | --- |
| post on each error | ratio over a threshold |
| lodash.debounce | for and group_wait |
| channel per team | routing tree |
| mute the channel | a silence with an end |
