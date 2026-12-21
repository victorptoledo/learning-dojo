# What C++20 Lacks Next to C++23

The phases of this track teach C++23. A project that still compiles with `-std=c++20` (or
`set(CMAKE_CXX_STANDARD 20)`) cannot use what C++23 added: the standard library declares those
names only in C++23 mode, so GCC reports `'expected' is not a member of 'std'` even though the
header is there. This lesson lists what is missing and the C++20 way to write each. It relies on
the previous lesson and on Errors: Exceptions, Exception Safety and std::expected
(Intermediate).

## Errors without std::expected

```cpp
// C++23
std::expected<Config, ParseError> parse(std::string_view text);

// C++20: a variant, or a small struct with an optional
std::variant<Config, ParseError> parse(std::string_view text);

auto result = parse(text);
if (auto* error = std::get_if<ParseError>(&result)) {
    report(*error);
} else {
    use(std::get<Config>(result));
}
```

The monadic `and_then`, `transform` and `or_else` (C++23, also on `std::optional`) become `if`
statements.

## Output without std::print

`std::format` is C++20; `std::print` and `std::println` are C++23. Print the formatted string:
`std::cout << std::format("{}: {}\n", name, count);` or
`std::fputs(std::format(...).c_str(), stdout);`.

## Ranges

| C++23 | C++20 |
| --- | --- |
| `std::ranges::to<std::vector>()` at the end of a pipeline | A loop with `push_back`, or `std::ranges::copy(view, std::back_inserter(v))` |
| `std::views::enumerate(v)` | `for (std::size_t i = 0; i < v.size(); ++i)` |
| `std::views::zip(a, b)` | An index loop up to `std::min(a.size(), b.size())` |
| `std::views::chunk(v, n)`, `slide`, `stride`, `adjacent` | Index arithmetic |
| `std::views::join_with(", ")` | A loop that adds the separator before every item but the first |
| `std::ranges::fold_left`, `contains`, `find_last` | `std::accumulate`, `std::ranges::find(...) != end`, a reverse loop |
| `std::generator<T>` and `co_yield` | A class with `begin()` and `end()`, or fill a vector |

## Everything else

| C++23 | C++20 |
| --- | --- |
| `s.contains("x")` on `std::string` and `std::string_view` | `s.find("x") != std::string::npos` |
| `std::flat_map`, `std::flat_set` | A sorted `std::vector` with `std::ranges::lower_bound` |
| `std::mdspan` | Index arithmetic `data[row * width + col]` |
| Deducing this, `void f(this Self& self)` | A const and a non-const overload, or CRTP |
| `std::unreachable()`, `std::to_underlying(e)` | `__builtin_unreachable()`, `static_cast<std::underlying_type_t<E>>(e)` |
| `auto(x)`, `0uz`, `[[assume(x)]]`, `std::stacktrace` | A copy, `std::size_t{0}`, nothing, a platform library |

## Further reading

- [C++23 (cppreference)](https://en.cppreference.com/w/cpp/23)
- [libstdc++ implementation status](https://gcc.gnu.org/onlinedocs/libstdc++/manual/status.html)
