Parse one log line. `logconv.hpp` declares `Record`, `ParseError` and `parse_line`; write
`parse_line` in `logconv.cpp`.

A line has four parts, separated by **one** space:

| Part | Form |
| --- | --- |
| time | `YYYY-MM-DDTHH:MM:SS`, optionally `.mmm` (exactly three digits), then `Z` or an offset `+HH:MM` / `-HH:MM` |
| level | `DEBUG`, `INFO`, `WARN` or `ERROR` |
| message | a quoted string |
| fields | zero or more ` key=value`: the key is one or more of `a-z 0-9 _ .`, the value is a quoted string or one or more characters other than space, `"` and `=` |

- Quoted strings know four escapes: `\"`, `\\`, `\n` and `\t`.
- The time must be a real one (`2026-02-30` and `24:00:00` are not) and is stored in UTC:
  `2026-01-01T00:30:00+01:00` is `2025-12-31T23:30:00Z`.
- Fields keep their order; the same key may appear twice.

A bad line gives the column (counting from 1) where the problem starts, and its kind:

| Kind | Column |
| --- | --- |
| `BadTime` | always 1: a missing, malformed or impossible time, or no space after it |
| `BadLevel` | where the level starts (also when nothing follows it) |
| `BadMessage` | where the message should start, when it is not a quote |
| `Unterminated` | the opening quote of a string that never closes, or the backslash of an unknown escape |
| `BadField` | where the field starts (its key); a missing space before it, or a trailing space, points at that character |

Build the time with `std::chrono::year_month_day` and check it with `ok()`; then
`sys_days{date} + hours + minutes + ... - offset`. Read the digits yourself or with
`std::from_chars`, and check that every one of them is a digit.
