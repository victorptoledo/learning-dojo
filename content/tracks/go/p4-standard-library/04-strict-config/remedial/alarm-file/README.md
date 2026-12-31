# Alarm File

Practice for *Strict Config*. An alarm clock keeps its settings in JSON. Write `alarm.go`:

```json
{"time": "07:30", "label": "Work", "snooze": 0}
```

| Function or method | Does |
| --- | --- |
| `Clock.MarshalText` | Writes a time of day as `"07:30"`: always two digits each |
| `Clock.UnmarshalText` | Reads exactly that form, from `00:00` to `23:59`. Anything else (`"7:30"`, `"24:00"`, `""`) is an error that wraps `ErrBadClock` |
| `Load(r io.Reader) (Alarm, error)` | Decodes **one** JSON object, strictly (see below), and fills in the default |
| `Save(w io.Writer, a Alarm) error` | Writes the alarm as one line of JSON. An empty `label` and a nil `snooze` are left out |

`Clock` holds the minutes since midnight. JSON uses `MarshalText` and `UnmarshalText` by itself, so
`"time"` is a string in the file.

`Load` refuses:

- a field that is not in `Alarm` (`"lable"`), with `DisallowUnknownFields`;
- anything after the object, except white space: `ErrTrailingData`;
- a missing `time`: `ErrNoTime`.

A decoding error is wrapped as `"load alarm: ..."`, so `errors.Is(err, ErrBadClock)` still works.

`snooze` is a number of minutes. When it is **missing**, `Load` sets it to `DefaultSnooze`; an
explicit `0` stays 0. That is why the field is a pointer, and `time` is one too.

The struct tags are yours to write. Tools: `json.NewDecoder`, `DisallowUnknownFields`, a second
`Decode` that must give `io.EOF`, `omitempty`, `new(expression)`, `time.Parse("15:04", ...)` (which
also accepts `"7:30"`, so check the length).

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
