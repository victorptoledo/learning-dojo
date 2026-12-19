Write records back. Specialise `std::formatter<dojo::Record>` (outside `namespace dojo`), with
`parse` in the header (it is `constexpr`) and `format` in `logconv.cpp`. Three styles:

| Spec | Writes |
| --- | --- |
| `{}` | **logfmt**: `2026-05-01T07:00:04.250Z WARN "message" key=value`. The time is UTC with milliseconds and `Z`; the message is always quoted; a value is quoted only when it is empty or has a space, `"`, `=`, `\`, newline or tab. Escapes as in stage 1, so `parse_line` reads it back equal. |
| `{:json}` | One JSON object: `{"at":"...Z","level":"warn","message":"...","fields":{"k":"v"}}`. The level in lower case; `"` `\` newline and tab escaped as in JSON, other characters below 0x20 as `\u00XX` (lower-case hex). |
| `{:short}` | `HH:MM:SS`, the level's letter (`D`, `I`, `W`, `E`), the message: `07:00:04 W disk full`. No fields. |

Any other spec throws `std::format_error`. With a format string known at compile time, as in
`std::format("{:yaml}", record)`, that error stops the build: try it.

The chrono formatters write a time point for you: `{:%FT%T}` prints the milliseconds of a
`sys_time<milliseconds>`, and `std::chrono::floor<std::chrono::seconds>` drops them.
