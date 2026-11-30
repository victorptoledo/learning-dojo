# Notification Hub (Python)

`Notifier.send` delivers SMS and email notifications from one `match`. The SMS branch deals
with the operator library's quirks inline, the email branch splits subject and body, and
duplicate suppression (the same message within ten minutes is dropped) is mixed into the same
method. Adding a push channel, or turning suppression off for email only, means editing it.

Use everything from this phase: **Strategy** (each channel is a `Channel`), **Adapter** (the
SMS library and the mailer behind `Channel`), **Decorator** (suppression wraps any channel)
and a **factory** method that wires the production setup. `legacy_sms_gateway.py` and
`mailer.py` are libraries: do not change them.

## The target design

| Module | What it holds |
| --- | --- |
| `channel.py` | `Channel`, a `@runtime_checkable` `Protocol` with `deliver(message) -> None`; it raises `DeliveryError` on failure |
| `sms_channel.py` | `SmsChannel(operator)`. Removes `+` and spaces from the number; a text over 160 characters becomes its first 157 plus `"..."`; a `False` from the library raises `DeliveryError(f"sms to {to} failed")` (the original `to`). |
| `email_channel.py` | `EmailChannel(mailer)`. The text up to the first `\n` is the subject and the rest the body; with no newline, the body is `""`. |
| `deduplicating_channel.py` | `DeduplicatingChannel(inner, clock, window)`, with a clock that returns a `datetime` and a `timedelta` window. Drops a message **equal** to one it delivered less than `window` ago; at exactly `window` it sends again. Only successful deliveries are remembered. A zero or negative window raises `ValueError`. |
| `notifier.py` | `Notifier(channels)` with a mapping of name to channel; `send(message)` delivers through the channel named in the message, an unknown one raises `ValueError(f"unknown channel: {name}")`; `channels()` lists the names, sorted. The classmethod `standard(operator, mailer, clock)` wires `"sms"` and `"email"`, each in a `DeduplicatingChannel` with a ten-minute window. |

## What the grading tests check

- SMS cleaning and cutting, failures as exceptions, and the email subject split.
- Suppression inside and outside the window, per message, with a clock the test moves.
- A failed delivery is not remembered, so it can be retried at once.
- A new channel works without changing `Notifier`; `standard(...)` behaves like the old class.
- `Notifier` holds only its mapping and has no `match`, no comparisons (of names or times),
  no `isinstance`, and calls neither `send_sms` nor `send`; only `sms_channel.py` calls
  `send_sms`.

The visible tests describe the target design, so they fail to import until the channel
modules exist.
