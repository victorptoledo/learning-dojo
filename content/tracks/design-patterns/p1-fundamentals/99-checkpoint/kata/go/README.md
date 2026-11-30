# Notification Hub (Go)

`Notifier.Send` delivers SMS and email notifications from one `switch`. The SMS branch deals
with the operator library's quirks inline, the email branch splits subject and body, and
duplicate suppression (the same message within ten minutes is dropped) is mixed into the same
method. Adding a push channel, or turning suppression off for email only, means editing it.

Use everything from this phase: **Strategy** (each channel is a `Channel`), **Adapter** (the
SMS library and the mailer behind `Channel`), **Decorator** (suppression wraps any channel)
and a **factory** function that wires the production setup. `libraries.go` holds
`LegacySmsGateway` and `Mailer`: do not change it.

## The target design

| File | What it holds |
| --- | --- |
| `channel.go` | `type Channel interface { Deliver(message Message) error }` (errors wrap `ErrDelivery`) and `type ChannelFunc func(Message) error`, so a function is a channel |
| `sms.go` | `type SMSSender interface { SendSms(digits, body string) bool }` and `NewSmsChannel(operator SMSSender) *SmsChannel`. Removes `+` and spaces from the number; a text over 160 characters becomes its first 157 plus `"..."`; a `false` from the library is an error starting with `sms to <to> failed` (the original `To`) that wraps `ErrDelivery`. |
| `email.go` | `NewEmailChannel(mailer Mailer) *EmailChannel`. The text up to the first `\n` is the subject and the rest the body (`strings.Cut`). |
| `dedup.go` | `NewDeduplicatingChannel(inner Channel, clock func() time.Time, window time.Duration) (*DeduplicatingChannel, error)`. Drops a message **equal** (structs compare by value, so a `Message` is a map key) to one it delivered less than `window` ago; at exactly `window` it sends again. Only successful deliveries are remembered. A zero or negative window is an error. |
| `notifier.go` | `NewNotifier(channels map[string]Channel) Notifier`; `Send(message)` delivers through the channel named in the message, an unknown one is the error `unknown channel: <name>`; `Channels()` sorted. `Standard(operator SMSSender, mailer Mailer, clock func() time.Time) Notifier` wires `"sms"` and `"email"`, each in a `DeduplicatingChannel` with a ten-minute window. |

## What the grading tests check

- SMS cleaning and cutting, failures as errors, and the email subject split.
- Suppression inside and outside the window, per message, with a clock the test moves.
- A failed delivery is not remembered, so it can be retried at once.
- A new channel (a `ChannelFunc`) works without changing `Notifier`; `Standard(...)` behaves
  like the old type.
- `Notifier` has one field, its map; `notifier.go` has no `switch`, no string comparison, no
  time arithmetic and no calls to the clock, `SendSms` or the mailer; only `sms.go` calls
  `SendSms`.
- `go vet` and `gofmt` are happy.

The visible tests in `notifier_test.go` describe the target design, so they do not compile
until `Channel` and its implementations exist.
