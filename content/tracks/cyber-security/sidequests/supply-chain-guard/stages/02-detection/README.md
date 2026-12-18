Write detection rules. An **event** is a dict with a `time` (seconds) and any fields.

| Name | Does |
| --- | --- |
| `matches(selection, event)` | every field of the selection matches the event |
| `run_rules(rules, events)` | the alerts, see below |

**Selections.** A key is a field name, optionally with a modifier: `cmd|contains`,
`image|startswith`, `image|endswith`, `cmd|re` (a regex `search`). A value that is a list
matches when any of its values does. Strings compare case-insensitively (except `re`); other
values compare with `==`, and a string never equals a number. A missing field never matches.
An unknown modifier is a `ValueError`.

**Rules** are dicts: `id`, `level`, `selection`, an optional `filter` (an event that matches it
is ignored by the rule) and an optional `count`: `{"by": field, "at_least": n, "within": seconds}`.

**Running.** Take the events in time order. A rule without `count` gives one alert per
matching event. A rule with `count` keeps, per value of the `by` field, the times of its
matching events in the last `within` seconds (an event exactly `within` seconds older than the
current one no longer counts); when they reach `at_least`, it alerts and starts that window
again from empty.

An alert is `{"rule", "level", "time", "key", "events"}`: `key` is the `by` value (`None`
without `count`), `events` how many events made it (1 without `count`). Return them sorted by
time, then rule id.
