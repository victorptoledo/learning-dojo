# What C++23 Added over C++20

C++23 (ISO/IEC 14882:2024, published in October 2024) is the standard the phases of this track
teach. This lesson collects what it added over C++20 in one place, so you can tell C++23 code
from older code. It relies on the Fundamentals phase. GCC 16 supports all of it; in libstdc++,
`std::print` and `std::generator` need GCC 14 and `std::flat_map` GCC 15.

## Language

- **Deducing this**: an explicit object parameter, `auto& get(this auto& self)`, replaces a const
  and a non-const overload, and makes recursive lambdas simple.
- **Multidimensional subscript**: `operator[](std::size_t row, std::size_t col)`, called as
  `m[row, col]`, and `static operator()` and `static operator[]`.
- **`if consteval`**, **`auto(x)`** (a decayed copy), **`[[assume(x)]]`**, the **`uz`** suffix
  for `std::size_t` literals, and `#elifdef`, `#elifndef` and `#warning`.
- **Lifetime of temporaries in range-for**: `for (auto x : make().items())` no longer dangles.

## Library

| Feature | What it does |
| --- | --- |
| `std::expected<T, E>` | A value or an error, with `and_then`, `transform` and `or_else` (also added to `std::optional`) |
| `std::print`, `std::println` | Formatted output to `stdout` or a `FILE*`, with correct Unicode on consoles |
| `std::ranges::to<C>()` | Collects a view into a container |
| `views::enumerate`, `zip`, `chunk`, `slide`, `stride`, `adjacent`, `join_with`, `cartesian_product`, `repeat`, `as_const` | New views |
| `ranges::fold_left`, `contains`, `starts_with`, `find_last` | New algorithms |
| `std::generator<T>` | A lazy range written with `co_yield` |
| `std::flat_map`, `std::flat_set` | Sorted maps and sets stored in vectors |
| `std::mdspan` | A multidimensional view of contiguous data |
| `std::move_only_function`, `std::stacktrace`, `std::unreachable`, `std::to_underlying`, `std::byteswap` | Smaller utilities |
| `string::contains`, `std::spanstream`, formatting ranges with `{}` | Text |
| `import std;` | The whole standard library as a module |

```cpp
std::expected<int, std::string> parse_port(std::string_view text);

auto port = parse_port(input).and_then(check_range);
if (port) {
    std::println("listening on {}", *port);
}

for (auto [i, line] : std::views::enumerate(lines)) {
    std::println("{:>3}: {}", i + 1, line);
}
auto pairs = std::views::zip(names, ages) | std::ranges::to<std::vector>();
```

## Removed and deprecated

Garbage collection support is removed; `std::string` and `std::string_view` can no longer be
built from `nullptr`; `std::aligned_storage` and `std::aligned_union` are deprecated.

## Further reading

- [C++23 (cppreference)](https://en.cppreference.com/w/cpp/23)
- [C++ Standards Support in GCC](https://gcc.gnu.org/projects/cxx-status.html)
