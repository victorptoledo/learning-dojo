Write `Parse(r io.Reader) ([]Event, error)`. `Event`, `ParseError` and its `Error` method are
declared in `calendar.go`.

**Lines.** Lines end in `\n` or `\r\n`. A line that starts with a space or a tab continues the
previous one: drop the line break and that one character (*unfolding*). Empty lines are
skipped. Each logical line is `NAME[;PARAM=VALUE...]:VALUE`; names of properties and
parameters are case-insensitive, and a parameter value may be in double quotes.

**Components.** `BEGIN:X` and `END:X` nest. Each `VEVENT` directly inside the outer component
gives one `Event`, in file order. Other components (`VTIMEZONE`, `VALARM` inside an event...)
and unknown properties are skipped.

| Property | Event field |
| --- | --- |
| `UID` | `UID`, required |
| `SUMMARY` | `Summary`, with the escapes `\\` `\;` `\,` `\n` `\N` |
| `DTSTART` | `Start`, required |
| `DTEND` or `DURATION` | `End`: exactly one of them; it must be after `Start` |

A date-time is `YYYYMMDDTHHMMSS` and either ends in `Z` (UTC) or has a `TZID` parameter (an IANA
zone such as `Europe/Lisbon`; the time is in that zone). A time with neither (*floating*), a
`Z` with a `TZID`, and an all-day `VALUE=DATE` are errors. A duration is `P[nW][nD][T[nH][nM][nS]]`
with at least one part: `PT45M`, `P1DT2H`, `P2W`.

**Errors** are `*ParseError` with the line where the problem starts (counting from 1, the first
line of a folded property) and a message. The tests look for a word of the message:

| Problem | Line | Message has |
| --- | --- | --- |
| no `:` in a line | that line | `colon` |
| a continuation line first | 1 | `continuation` |
| a bad escape | the property | `escape` |
| floating time, unknown zone, `Z` with `TZID`, all-day | the property | `floating`, `time zone`, `TZID`, `all-day` |
| a bad date-time or duration | the property | `date-time`, `duration` |
| no `UID`, no `DTSTART`, neither or both of `DTEND` and `DURATION`, an end not after the start | the `BEGIN:VEVENT` | `UID`, `DTSTART`, `DTEND`, `both`, `before` |
| `END:X` that does not close the last `BEGIN` | the `END` | `close` |
| a `BEGIN` still open at the end | the `BEGIN` | `never closed` |

`bufio.Scanner` reads lines; `time.ParseInLocation` reads a date-time in a zone and refuses
the 30th of February for you.
