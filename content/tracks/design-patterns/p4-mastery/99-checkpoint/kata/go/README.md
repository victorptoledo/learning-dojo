# Notification Dispatcher (final exam, Go)

`Dispatcher` sends notifications by email, SMS and push, and holds SMS and push messages during
quiet hours. Three teams each added a layer "to make it extensible": a global `Config`
singleton, a `NotificationStrategy` per channel, a `NotificationStrategyFactory` for the
strategies and a `NotificationStrategyFactoryProvider` singleton for the factory. Under all
that, `Send` still compares the channel name twice, keeps held messages in two parallel
slices, and repeats the quiet-hours rule four times.

This exam is about judgement: **remove** the patterns that cost more than they give, and keep
or add the ones that pay. The visible characterisation tests pass now; keep them green after
every small step.

## The rules

The public API of package `notify` stays exactly as it is: `NewDispatcher()`, `Send(channel,
user, text string, hour int) (bool, error)`, `ReleaseHeld(hour int) (int, error)`, `Sent()
[]string`, `Held() []string` and `CostCents() int64`, with the same results and the same error
messages. Inside, you are free, with these constraints:

1. **Replace the type code with a sealed interface.** In `channel.go`, declare `type Channel
   interface` with `Format(user, text string) string`, `CostCents() int64`,
   `WaitsForQuietHours() bool` and one **unexported** method, so only this package can
   implement it; implement it with exactly three struct types (email, SMS, push), and add
   `ParseChannel(name string) (Channel, error)` (the exact lower-case names; anything else is
   the error `unknown channel: <name>`). Each channel name may appear as a string literal at
   most once in all your files.
2. **Remove the needless indirection.** No type whose name ends with `Factory`, `Provider` or
   `Strategy`; no function with `Instance` in its name; no package-level `var` (constants are
   fine).
3. **No long functions.** No function or function-literal body has more than 15 lines of code
   (blank lines and comments do not count).
4. **A smaller dispatcher.** `dispatcher.go` has at most 80 lines of code, no `switch`,
   compares no strings with literals, and keeps no parallel slices: `Dispatcher` has at most two
   slice fields.

## What it does today

- Channels: `email` formats `EMAIL <user>: <text>`, costs 0 and is sent at any hour; `sms`
  formats `SMS <user>: <text>`, cutting a text longer than 160 characters to its first 157 plus
  `...`, and costs 5 cents; `push` formats `PUSH <user>: <text>` with only the first 40
  characters of the text, and costs 1 cent.
- Errors, checked in this order: an unknown channel, a blank text (`text is required`), an
  hour outside 0–23 (`hour must be 0-23`).
- Quiet hours run from 22:00 to 06:59. During them an SMS or a push is **held**: `Send`
  returns `false`, the formatted message goes to `Held()`, and it costs nothing yet.
- `ReleaseHeld(hour)` does nothing and returns 0 during quiet hours; otherwise it sends every
  held message in order, adds their cost and returns how many it sent.
- `Sent()` and `Held()` return copies.

## What the grading tests check

- Formats, cuts, costs, quiet-hour boundaries, held messages and their release, every error.
- `Channel` as described in rule 1, and each channel's rules on its own.
- Rules 2 to 4, read from your code with `go/ast` and `reflect`.
- `go vet` and `gofmt` are happy.

> Tip: start by moving one channel's format, cost and quiet-hours behaviour into a struct that
> implements `Channel`, and make the factory return it. When all three are structs, the
> factory, its provider and the strategies have nothing left to do: delete them, then the
> config.
