# What C++26 Adds over C++23

The ISO committee finished C++26 in March 2026; national bodies still had to approve it, and in
December 2026 it was not yet published as an ISO standard, so details, mostly of contracts, may
still change. The phases of this track teach C++23. This lesson shows what comes next. It relies
on the Intermediate phase; the next lesson says which compilers support what.

## Reflection

The compiler can describe a program to itself at compile time. `^^T` is a reflection of `T`, a
value of type `std::meta::info`; functions in `<meta>` query it; `[: r :]` (a splice) turns it
back into code; and `template for` repeats a statement for each element of a compile-time range.

```cpp
template <typename E>
std::string to_string(E value) {
    template for (constexpr auto e : std::define_static_array(std::meta::enumerators_of(^^E))) {
        if (value == [:e:]) {
            return std::string(std::meta::identifier_of(e));
        }
    }
    return "<unknown>";
}
// to_string(Color::green) == "green"
```

Serialisation, command-line parsers and enum names no longer need macros or code generators.

## Contracts

Preconditions, postconditions and assertions that are part of the declaration:

```cpp
int divide(const int a, const int b)
    pre(b != 0)
    post(r : r * b <= a);   // parameters used in post must be const

contract_assert(queue.size() <= capacity);
```

A build chooses what a violated contract does: `ignore`, `observe` (report and continue),
`enforce` (report and terminate) or `quick_enforce` (terminate at once).

## More language

| Feature | Example |
| --- | --- |
| Pack indexing | `Ts...[0]`, `args...[1]` |
| Deleted with a reason | `void f(int) = delete("use f(long)");` |
| A placeholder name | `auto [_, y] = point;` (`_` may repeat) |
| Structured binding packs | `auto [first, ...rest] = tuple;` inside a template |
| `#embed` | A directive that puts a file's bytes into an array initializer |
| `constexpr` exceptions and placement new | `throw` inside constant evaluation |
| Erroneous behaviour | Reading an uninitialised local gives an "erroneous value" chosen by the implementation, and may be diagnosed, instead of being undefined behaviour |
| `static_assert` with a computed message | `static_assert(sizeof(T) == 4, why<T>())`, with a `constexpr` function |

## Library

| Feature | What it does |
| --- | --- |
| `std::execution` (senders and receivers) | A standard model for asynchronous and parallel work |
| `std::inplace_vector<T, N>` | A vector with a fixed capacity and no heap allocation |
| `std::simd` | Portable SIMD types |
| `std::hive` | A container whose elements never move |
| `std::function_ref`, `std::copyable_function` | Non-owning and copyable callable wrappers |
| `std::views::concat`, `std::optional` as a range | More ranges |
| `<linalg>`, `std::submdspan` | Linear algebra on `mdspan` |
| `std::saturating_add` and friends, `<stdckdint.h>` | Arithmetic that clamps or reports overflow |
| `<debugging>`, `<text_encoding>`, hazard pointers and RCU | Smaller additions |
| A hardened standard library | Bounds checks on `operator[]`, `front()` and others when enabled |

## Further reading

- [C++26 (cppreference)](https://en.cppreference.com/w/cpp/26)
- [C++ Standards Support in GCC](https://gcc.gnu.org/projects/cxx-status.html)
