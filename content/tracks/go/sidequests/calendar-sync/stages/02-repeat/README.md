Events repeat. Add to `Event`:

```go
Rule   *Rule       // nil when the event does not repeat
Except []time.Time // EXDATE: starts that do not happen
```

and parse `RRULE` and `EXDATE` (one or more date-times separated by commas, written like
`DTSTART`) into them. The `Rule` type is yours; the tests only check that it is `nil` for an
event without `RRULE`. A rule has `FREQ=DAILY` or `FREQ=WEEKLY` and optionally `INTERVAL=n`
(1 by default), `BYDAY=MO,WE,...` (weekly only), and `COUNT=n` or `UNTIL=YYYYMMDDTHHMMSSZ`
(in UTC, included), not both. Anything else, a part given twice or a number below 1 is a
`ParseError` on the `RRULE` line.

```go
type Occurrence struct{ Start, End time.Time }

func (e Event) Occurrences(from, to time.Time) []Occurrence
```

returns, in order, the occurrences that overlap `[from, to)`: those that end after `from`
and start before `to`. Every occurrence lasts `End - Start` of the event.

- **Daily**: the start, then every `INTERVAL` days, at the **same wall-clock time in the
  start's zone**. A stand-up at 09:30 in Lisbon stays at 09:30 when the clocks change, so
  it moves by an hour in UTC. `time.Date(y, m, d+n, hh, mm, ss, 0, loc)` does it; adding
  `24 * time.Hour` does not.
- **Weekly**: weeks start on Monday. In the start's week and every `INTERVAL`-th week after it,
  the days of `BYDAY` (the start's weekday when there is none), never before the start.
- `COUNT` counts occurrences from the start, before `EXDATE` takes any away. Without `COUNT`
  or `UNTIL` a rule never ends: stop once an occurrence starts at or after `to`.
