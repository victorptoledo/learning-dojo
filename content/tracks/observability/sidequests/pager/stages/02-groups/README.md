A broken database makes fifty alerts fire within a minute. People need **one** message about it, a new one when something
changes, and a reminder if it goes on.

`Notifier(group_by, group_wait, group_interval, repeat_interval)`: `group_by` is a list of label names, and the rest are
seconds.

- **`receive(alerts, now)`** takes a list as `evaluate` returns it. Pending alerts are ignored. A firing alert joins the
  group with its values of the `group_by` labels (`""` for a missing one), and stays there until it comes as resolved.
- **`tick(now)`** returns the messages that are due, with the oldest group first:

```python
{"group": {"service": "shop"}, "firing": [labels, ...], "resolved": [labels, ...]}
```

Both lists are sorted by the labels. When is a group **looked at**?

1. For the first time, `group_wait` seconds after the group began with its first firing alert.
2. After that, `group_interval` seconds after the last look, whether or not that look produced a message.

A tick that comes late looks at the group once, at the time of the tick. A look produces a message when:

- an alert is firing that no message of this group has mentioned yet; or
- an alert that was in a message as firing has been resolved; or
- something is still firing, and the last message is at least `repeat_interval` seconds old.

The message contains **all** alerts that are firing now, and those that were resolved since the last message. An alert that
came and went between two looks is never mentioned. A group in which nothing fires any more is removed after the look, and
the next alert starts a new one, with its `group_wait`.

> [!TIP]
> Keep two things per group: what is firing now, and what people were last told. Every rule above compares the two.
