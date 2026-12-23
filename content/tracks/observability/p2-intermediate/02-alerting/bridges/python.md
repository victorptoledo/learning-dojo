---
from: python
status: draft
concept: "Rules and routing for alerts"
from_way: "A cron script checks a number and calls a chat webhook."
native_way: "The rule is evaluated every 30 seconds with state: pending, firing, resolved."
sensei_tip: "The state is what your script lacks. It remembers that it already told you, waits before shouting, and says when it is over."
---

| Python world | Alerting |
| --- | --- |
| cron and if value > limit | alert rule with for |
| requests.post(webhook) | receiver |
| a flag file: already sent | repeat_interval |
| no output from cron | absent and a dead man's switch |
