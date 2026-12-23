# Sidequest: The pager

You configured Alertmanager in the Intermediate phase, and five settings decided who slept. Now build what is behind
them, in one module, `pager.py`, in four stages:

1. **States:** from the results of rules to alerts that are pending, firing or resolved.
2. **Groups:** one message for fifty alerts, at the right moments, and repeated while it lasts.
3. **Muting:** silences that need a reason and an end, and causes that mute their symptoms.
4. **Calling people:** retries, escalation, acknowledgement, and an alarm for when the alarms themselves are dead.

Nothing here sleeps or reads a clock: every method gets `now`, in seconds. That is what makes a program about time
testable, and it is worth copying. How it is checked: pytest plays scenarios against the classes that each stage README
names. Use only the standard library. Run your tests locally with `uv run pytest`.

When you are done, `[A]` copies a review prompt: ask an AI which failures would still leave your team asleep during an
outage, and which of them a product such as PagerDuty covers.
