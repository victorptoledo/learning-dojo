# Notification Dispatcher (final exam, TypeScript)

`Dispatcher` sends notifications by email, SMS and push, and holds SMS and push messages during
quiet hours. Three teams each added a layer "to make it extensible": a global `Config`
singleton, a `NotificationStrategy` per channel, a `NotificationStrategyFactory` for the
strategies and a `NotificationStrategyFactoryProvider` singleton for the factory. Under all
that, `send` still compares the channel name twice, keeps held messages in two parallel arrays,
and repeats the quiet-hours rule four times.

This exam is about judgement: **remove** the patterns that cost more than they give, and keep
or add the ones that pay. The visible characterisation tests pass now; keep them green after
every small step.

## The rules

The public API of `Dispatcher` in `dispatcher.ts` stays exactly as it is: `send(channel, user,
text, hour): boolean`, `releaseHeld(hour): number`, `sent(): string[]`, `held(): string[]` and
`costCents(): number`, with the same results, the same errors (`RangeError`) and the same
messages. Inside, you are free, with these constraints:

1. **Replace the type code with a closed union.** In `channel.ts`, write one class per channel
   (email, SMS, push), each with `format(user, text)`, `costCents()` and
   `waitsForQuietHours()`, declare `type Channel = Email | Sms | Push` (your names), and export
   `parseChannel(name): Channel` (the exact lower-case names; anything else, `"toString"`
   included, throws `RangeError("unknown channel: " + name)`). Each channel name may appear as
   a string literal at most once in all your sources.
2. **Remove the needless indirection.** No class, interface or type whose name ends with
   `Factory`, `Provider` or `Strategy`; no `getInstance`; no static field that is not
   `readonly`; no module-level `let`.
3. **No long functions.** No function, method or arrow-function body has more than 15
   non-blank lines.
4. **A smaller dispatcher.** `dispatcher.ts` has at most 70 non-blank lines (comments count as
   blank), no `switch`, compares no strings with literals, and keeps no parallel arrays: a
   `Dispatcher` holds at most two arrays (keep its fields as plain `private readonly` fields,
   not `#private` ones, so the check can see them).

## What it does today

- Channels: `email` formats `EMAIL <user>: <text>`, costs 0 and is sent at any hour; `sms`
  formats `SMS <user>: <text>`, cutting a text longer than 160 characters to its first 157 plus
  `...`, and costs 5 cents; `push` formats `PUSH <user>: <text>` with only the first 40
  characters of the text, and costs 1 cent.
- Errors, checked in this order: an unknown channel, a blank or missing text (`"text is
  required"`), an hour outside 0–23 (`"hour must be 0-23"`).
- Quiet hours run from 22:00 to 06:59. During them an SMS or a push is **held**: `send`
  returns `false`, the formatted message goes to `held()`, and it costs nothing yet.
- `releaseHeld(hour)` does nothing and returns 0 during quiet hours; otherwise it sends every
  held message in order, adds their cost and returns how many it sent.
- `sent()` and `held()` return copies.

## What the grading tests check

- Formats, cuts, costs, quiet-hour boundaries, held messages and their release, every error.
- `Channel` as described in rule 1, and each channel's rules on its own.
- Rules 2 to 4, by reading your sources and by looking at a `Dispatcher`.

> Tip: start by moving one channel's format, cost and quiet-hours behaviour into a class, and
> make the factory return it. When all three are classes in the union, the factory, its
> provider and the strategies have nothing left to do: delete them, then the config.
