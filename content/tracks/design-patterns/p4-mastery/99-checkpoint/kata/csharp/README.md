# Notification Dispatcher (final exam, C#)

`Dispatcher` sends notifications by email, SMS and push, and holds SMS and push messages during
quiet hours. Three teams each added a layer "to make it extensible": a global `Config`
singleton, an `INotificationStrategy` per channel, a `NotificationStrategyFactory` for the
strategies and a `NotificationStrategyFactoryProvider` singleton for the factory. Under all
that, `Send` still compares the channel name twice, keeps held messages in two parallel lists,
and repeats the quiet-hours rule four times.

This exam is about judgement: **remove** the patterns that cost more than they give, and keep
or add the ones that pay. The visible characterisation tests pass now; keep them green after
every small step.

## The rules

The public API of `Dispatcher` stays exactly as it is: `bool Send(string channel, string user,
string? text, int hour)`, `int ReleaseHeld(int hour)`, `IReadOnlyList<string> Sent()`,
`IReadOnlyList<string> Held()` and `long CostCents()`, with the same results, the same
exceptions (`ArgumentException`) and the same messages. Inside, you are free, with these
constraints:

1. **Replace the type code with a closed hierarchy.** C# has no `sealed interface`, so add
   `abstract record Channel` whose constructors are all private (only the record copy
   constructor may be protected), with exactly three nested **sealed records** deriving from
   it (email, SMS, push), `static Channel Parse(string name)` (the exact lower-case names;
   anything else throws `ArgumentException("unknown channel: " + name)`) and the rules that
   vary by channel as abstract methods: `string Format(string user, string text)`, `long
   CostCents()` and `bool WaitsForQuietHours()`. Each channel name may appear as a string
   literal at most once in all your sources.
2. **Remove the needless indirection.** No type, nested ones included, whose name ends with
   `Factory`, `Provider` or `Strategy`; no `GetInstance`; no static field that is not
   `readonly` or `const`.
3. **No long methods.** No method, constructor or lambda body has more than 15 non-blank lines
   (lines holding only a brace do not count).
4. **A smaller dispatcher.** `Dispatcher.cs` has at most 60 lines (blank, comment and
   brace-only lines do not count), no `switch`, compares no strings with literals, and keeps
   no parallel lists: at most two list fields.

## What it does today

- Channels: `email` formats `EMAIL <user>: <text>`, costs 0 and is sent at any hour; `sms`
  formats `SMS <user>: <text>`, cutting a text longer than 160 characters to its first 157 plus
  `...`, and costs 5 cents; `push` formats `PUSH <user>: <text>` with only the first 40
  characters of the text, and costs 1 cent.
- Errors, checked in this order: an unknown channel, a blank or missing text (`"text is
  required"`), an hour outside 0–23 (`"hour must be 0-23"`).
- Quiet hours run from 22:00 to 06:59. During them an SMS or a push is **held**: `Send`
  returns `false`, the formatted message goes to `Held()`, and it costs nothing yet.
- `ReleaseHeld(hour)` does nothing and returns 0 during quiet hours; otherwise it sends every
  held message in order, adds their cost and returns how many it sent.
- `Sent()` and `Held()` return copies.

## What the grading tests check

- Formats, cuts, costs, quiet-hour boundaries, held messages and their release, every error.
- `Channel` as described in rule 1, and each channel's rules on its own.
- Rules 2 to 4, by reading your sources and by reflection.

> Tip: start by moving one channel's format, cost and quiet-hours behaviour into a nested
> record of `Channel`, and make the factory return it. When all three are records, the factory,
> its provider and the strategies have nothing left to do: delete them, then the config.
