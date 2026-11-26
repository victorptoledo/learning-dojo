# Notification Hub (TypeScript)

`Notifier.send` delivers SMS and email notifications from one `switch`. The SMS branch deals
with the operator library's quirks inline, the email branch splits subject and body, and
duplicate suppression (the same message within ten minutes is dropped) is mixed into the same
method. Adding a push channel, or turning suppression off for email only, means editing it.

Use everything from this phase: **Strategy** (each channel is a `Channel`), **Adapter** (the
SMS library and the mailer behind `Channel`), **Decorator** (suppression wraps any channel)
and a **factory** method that wires the production setup. `legacySmsGateway.ts` holds
libraries: do not change it.

## The target design

| Module | What it exports |
| --- | --- |
| `channel.ts` | `interface Channel { deliver(message: Message): void }`; it throws a `DeliveryError` on failure |
| `smsChannel.ts` | `class SmsChannel implements Channel`, built with a `LegacySmsGateway`. Removes `+` and spaces from the number; a text over 160 characters becomes its first 157 plus `"..."`; a `false` from the library throws `DeliveryError("sms to <to> failed")` (the original `to`). |
| `emailChannel.ts` | `class EmailChannel implements Channel`, built with a `Mailer`. The text up to the first `\n` is the subject and the rest the body; with no newline, the body is `""`. |
| `deduplicatingChannel.ts` | `class DeduplicatingChannel implements Channel`, `new DeduplicatingChannel(inner, clock, windowMs)`. Drops a message **equal** (same channel, recipient and text) to one it delivered less than `windowMs` ago; at exactly `windowMs` it sends again. Only successful deliveries are remembered. A zero or negative window throws a `RangeError`. |
| `notifier.ts` | `new Notifier(channels: ReadonlyMap<string, Channel>)`; `send(message)` delivers through the channel named in the message, an unknown one throws `RangeError("unknown channel: <name>")`; `channels()` lists the names, sorted. `static standard(operator, mailer, clock)` wires `"sms"` and `"email"`, each in a `DeduplicatingChannel` with a ten-minute window. |

A `Clock` is `{ now(): number }` in milliseconds, so `Date` itself is the system clock.

## What the grading tests check

- SMS cleaning and cutting, failures as exceptions, and the email subject split.
- Suppression inside and outside the window, per message, with a clock the test moves.
- A failed delivery is not remembered, so it can be retried at once.
- A new channel (an object literal) works without changing `Notifier`; `standard(...)`
  behaves like the old class.
- `Notifier` holds only its `Map` and has no `switch`, string comparison, `instanceof`, clock
  or `Date`, and calls neither `sendSms` nor `send`; only `smsChannel.ts` calls `sendSms`.

The visible tests describe the target design, so they do not type-check until `Channel` and
its implementations exist.
