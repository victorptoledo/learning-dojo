Move work to the compiler. In `logconv.hpp`, all usable in constant expressions:

| Name | Does |
| --- | --- |
| `crc32(text)` | CRC-32 (IEEE, reflected polynomial `0xEDB88320`, initial value and final xor `0xFFFFFFFF`): `crc32("123456789") == 0xCBF43926`. A `constexpr` function. |
| `kCrcTable` | Its 256-entry table, an `inline constexpr std::array<std::uint32_t, 256>` built by a `constexpr` function, never written by hand. |
| `LevelMask` | A set of levels: `contains(level)`, `bits()` (bit `n` is the level whose value is `n`), `==`; default-constructed it is empty. |
| `parse_levels(text)` | `"*"` (all), `"WARN|ERROR"` (a list, repeats allowed) or `"INFO+"` (that level and above). Anything else throws `std::invalid_argument`: in a constant expression that is a compile error. |
| `level_named(text)` | `std::optional<Level>` for `DEBUG`, `INFO`, `WARN` or `ERROR`. Move it from `logconv.cpp`, so both `parse_line` and `parse_levels` use it. |

And a function template for the value of a field:

```cpp
template <Loggable T>
std::string to_field(const T& value);
```

`Loggable` is your concept: integers (`bool` too), floating point, `std::chrono::duration` and
anything convertible to `std::string_view`. Any other type must not compile. With
`if constexpr`: `bool` is `true`/`false`; integers with `std::to_chars`; floating point with
`{}`; seconds as `3s`; any other duration in milliseconds, `250ms` or `120000ms` for 2 min;
text as it is.

A trait `is_duration<T>` (a primary template plus a partial specialisation for
`std::chrono::duration<Rep, Period>`) tells durations apart.
