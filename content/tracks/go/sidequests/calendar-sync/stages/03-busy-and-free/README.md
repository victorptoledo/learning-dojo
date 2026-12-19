Answer the question people ask: when is everyone busy, and when is there a gap?

```go
type Interval struct{ Start, End time.Time }

func Busy(events []Event, from, to time.Time) []Interval
func Free(busy []Interval, from, to time.Time, min time.Duration) []Interval

type Report struct {
	From time.Time  `json:"from"`
	To   time.Time  `json:"to"`
	Busy []Interval `json:"busy"`
	Free []Interval `json:"free,omitempty"`
}
```

- `Busy`: every occurrence of every event that overlaps `[from, to)`, clipped to the window,
  sorted, with intervals that overlap **or touch** (09:00-10:00 and 10:00-11:00) merged into
  one. No events: an empty result.
- `Free`: the gaps between the busy intervals inside `[from, to)` that last at least `min`
  (and more than zero), in order.
- **JSON**: an `Interval` is `{"start":"...","end":"..."}` in RFC 3339 **UTC**
  (`2026-07-01T08:00:00Z`), whatever its zone: give it a `MarshalJSON` method. A `time.Time`
  in a `Report` already marshals as RFC 3339; give `From` and `To` in UTC.

Sort with `slices.SortFunc` and `time.Time.Compare`, then merge in one pass.
