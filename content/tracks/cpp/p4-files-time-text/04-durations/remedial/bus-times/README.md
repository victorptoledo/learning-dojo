# Bus Times

Practice for *Durations and Timestamps*. Write the functions in `bus.cpp` and the `parse` member of the
formatter in `bus.hpp` (it is `constexpr`, so it lives in the header).

| Name | Does |
| --- | --- |
| `parse_clock(text)` | `"07:45"` as a `ClockTime`: exactly two digits, `:` and two digits. `TimeError::BadFormat` for another shape, `TimeError::BadTime` for an hour above 23 or a minute above 59 |
| `clock_text(time, twelve_hours)` | `"07:45"`, or `"7:45 am"` with `twelve_hours`. Midnight is `"12:00 am"` and noon is `"12:00 pm"` |
| `std::format("{}", time)` | `clock_text(time, false)` |
| `std::format("{:12}", time)` | `clock_text(time, true)`. Any other option is a `std::format_error` thrown by `parse` |
| `waiting(now, bus)` | The minutes from `now` to the next time the clock shows `bus`: `23:50` to `00:10` is 20 min, and the same time is 0 |
| `next_day(date, weekday)` | The first `weekday` strictly **after** `date`; `std::nullopt` when the date does not exist |

```cpp
const auto bus = dojo::parse_clock("19:05");
std::format("{} = {:12}", *bus, *bus);                       // "19:05 = 7:05 pm"
dojo::next_day(2026y / 12 / 31, std::chrono::Monday);        // 2027-01-04
```

`parse` receives the text after `{:`, up to the end of the format string. Return an iterator to the
closing `}`.

Tools: `std::from_chars` or plain digits, `std::expected`, `std::chrono::sys_days`,
`std::chrono::weekday{days}`, and the difference of two weekdays, which is always 0 to 6 days.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
