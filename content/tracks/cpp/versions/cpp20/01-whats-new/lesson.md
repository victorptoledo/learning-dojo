# What C++20 Added over C++17

C++20 (ISO/IEC 14882:2020, published in December 2020) is the biggest change to C++ since C++11.
The phases of this track teach C++23, which builds on it; this lesson lists what C++20 added over
C++17, so you can tell C++20 code from older code and know what a C++20 compiler gives you. It
relies on the Fundamentals phase. GCC 10 to 11 and Clang 10 to 16 brought most of it; GCC 16
supports all of it.

## The big four

| Feature | What it is |
| --- | --- |
| **Concepts** | Named requirements on template parameters: `template <std::integral T>`, `requires` clauses and `auto` parameters (`void f(std::integral auto x)`) |
| **Ranges** | `std::ranges::sort(v)` on whole containers, projections, and lazy views such as `std::views::filter` and `std::views::transform`, chained with the pipe operator |
| **Coroutines** | `co_await`, `co_yield` and `co_return` in the language; the library types came later (`std::generator` in C++23) |
| **Modules** | `export module shapes;` and `import shapes;` instead of headers; build systems took years to follow (CMake 3.28) |

## Language

- **Three-way comparison**: `auto operator<=>(const Point&) const = default;` gives `<`, `<=`,
  `>` and `>=`, and a defaulted `operator==` gives `!=`.
- **Designated initializers**: `Options{.verbose = true, .retries = 3}`, in declaration order.
- **`consteval`** (always at compile time), **`constinit`** (initialised at compile time), and
  `constexpr` that may allocate, so `std::vector` and `std::string` work in constant expressions.
- **`using enum`**, **`[[likely]]`** and **`[[unlikely]]`**, **`[[no_unique_address]]`**,
  templates in lambdas (`[]<typename T>(T x) {}`) and `char8_t` for UTF-8.

## Library

| Header or function | What it does |
| --- | --- |
| `<format>`: `std::format("{:>8.2f}", x)` | Type-safe formatting, instead of `sprintf` and streams |
| `<span>`: `std::span<const int>` | A view of contiguous elements, instead of a pointer and a length |
| `std::jthread`, `std::stop_token` | A thread that joins in its destructor and can be asked to stop |
| `<latch>`, `<barrier>`, `<semaphore>`, `std::atomic_ref` | More synchronisation |
| `<chrono>` calendar and time zones | `2026y / std::chrono::May / 5d`, `std::chrono::zoned_time` |
| `<bit>`, `<numbers>`, `<source_location>` | `std::bit_cast`, `std::popcount`, `std::numbers::pi`, the caller's file and line |
| Small helpers | `map.contains(k)`, `s.starts_with("x")`, `std::erase_if(v, pred)`, `std::ssize(v)` |

## Deprecated

`[=]` capturing `this` implicitly, most compound operations on `volatile`, and a comma inside
`[]` (`a[i, j]`), which C++23 then gave a new meaning.

## Further reading

- [C++20 (cppreference)](https://en.cppreference.com/w/cpp/20)
- [C++ Standards Support in GCC](https://gcc.gnu.org/projects/cxx-status.html)
