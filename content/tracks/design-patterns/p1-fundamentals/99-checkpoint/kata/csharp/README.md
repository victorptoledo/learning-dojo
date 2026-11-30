# Notification Hub (C#)

`Notifier.Send` delivers SMS and email notifications from one `switch`. The SMS branch deals
with the operator library's quirks inline, the email branch splits subject and body, and
duplicate suppression (the same message within ten minutes is dropped) is mixed into the same
method. Adding a push channel, or turning suppression off for email only, means editing it.

Use everything from this phase: **Strategy** (each channel is an `IChannel`), **Adapter** (the
SMS library and the mailer behind `IChannel`), **Decorator** (suppression wraps any channel)
and a **factory** method that wires the production setup. `Libraries.cs` holds
`LegacySmsGateway` and `IMailer`: do not change it.

## The target design

| Type | What it does |
| --- | --- |
| `interface IChannel` | `void Deliver(Message message)`; throws `DeliveryException` on failure |
| `SmsChannel : IChannel` | `SmsChannel(LegacySmsGateway operator)`. Removes `+` and spaces from the number; a text over 160 characters becomes its first 157 plus `"..."`; a `false` from the library throws `DeliveryException($"sms to {to} failed")` (the original `To`). |
| `EmailChannel : IChannel` | `EmailChannel(IMailer mailer)`. The text up to the first `\n` is the subject and the rest the body; with no newline, the body is `""`. |
| `DeduplicatingChannel : IChannel` | `DeduplicatingChannel(IChannel inner, TimeProvider clock, TimeSpan window)`. Drops a message **equal** (records compare by value) to one it delivered less than `window` ago; at exactly `window` it sends again. Only successful deliveries are remembered. A zero or negative window throws `ArgumentException`. |
| `Notifier` | `Notifier(IReadOnlyDictionary<string, IChannel> channels)`; `Send(message)` delivers through the channel named in the message, an unknown one throws `ArgumentException($"unknown channel: {name}")`; `IReadOnlyList<string> Channels` sorted (ordinal) |
| `static Notifier Standard(LegacySmsGateway, IMailer, TimeProvider)` | `"sms"` and `"email"`, each wrapped in a `DeduplicatingChannel` with a ten-minute window |

## What the grading tests check

- SMS cleaning and cutting, failures as exceptions, and the email subject split.
- Suppression inside and outside the window, per message, with a clock the test moves.
- A failed delivery is not remembered, so it can be retried at once.
- A new channel works without changing `Notifier`; `Standard(...)` behaves like the old class.
- `Notifier` holds only its dictionary and has no `switch`, string comparison, `Equals`,
  clock or `DateTime`, and calls neither `SendSms` nor `Send`; only `SmsChannel.cs` calls
  `SendSms`.

The visible tests describe the target design, so the project does not compile until
`IChannel` and its implementations exist.
