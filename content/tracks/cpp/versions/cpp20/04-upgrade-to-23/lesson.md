# Moving C++20 Code to C++23

C++23 (ISO/IEC 14882:2024, published in October 2024) is the standard this track teaches. It is
a smaller step than C++20, and almost all C++20 code compiles unchanged. This lesson is a plan in
small steps, each easy to undo. It relies on the previous lessons of this folder and on Ranges,
Views, Projections and Generators (Advanced).

## Step 1: a compiler that knows C++23

Most C++23 language features arrived in GCC 11 to 14 and Clang 13 to 19; the library came later.
In libstdc++, `std::expected` is in GCC 12, `std::print` and `std::generator` in GCC 14,
`std::flat_map` and `std::flat_set` in GCC 15. Check each compiler you support against the status
pages, and build in CI with `-std=c++23` (or `CMAKE_CXX_STANDARD 23`) next to the C++20 build.

## Step 2: fix what C++23 rejects

| C++20 code | In C++23 | Fix |
| --- | --- | --- |
| `int& f(int&& x) { return x; }` | Error: simpler implicit move treats `x` as an rvalue in `return` | Return `int&&`, or `static_cast<int&>(x)` if you mean it |
| `std::string(nullptr)`, `std::string_view(nullptr)` | Error: the constructor is deleted | Pass an empty string, or check the pointer first |
| `a[i, j]` calling the comma operator | A multidimensional subscript | `a[(i, j)]` if you mean the comma, or better `a[j]` |
| `u"a" U"b"`, wide string concatenation of mixed kinds | Error | Use one prefix |
| `std::aligned_storage`, `std::aligned_union` | Deprecated | `alignas(T) std::byte buffer[sizeof(T)]` |

GCC 16 reports the first two as errors and the third as a warning (`-Wcomma-subscript`). Fix
them on the C++20 build first: the fixes compile in both modes.

## Step 3: switch and adopt

Set `CMAKE_CXX_STANDARD 23`, drop the C++20 build, then adopt, one change at a time:

- `std::expected<T, E>` with `and_then` and `transform` instead of `std::variant` results.
- `std::print` and `std::println` instead of `std::cout << std::format(...)`.
- `std::views::enumerate`, `zip`, `chunk`, `slide` and `std::ranges::to` instead of index loops.
- `std::flat_map` for small, read-mostly maps; `std::generator` for lazy sequences.
- Deducing this to merge const and non-const overloads; `string::contains`.

## Summary

Update compilers and add a C++23 build; fix references returned from rvalue references,
`std::string(nullptr)` and commas inside `[]`; switch the standard; then replace the C++20
workarounds with the C++23 features.

## Further reading

- [C++23 (cppreference)](https://en.cppreference.com/w/cpp/23)
- [C++ Standards Support in GCC](https://gcc.gnu.org/projects/cxx-status.html)
- [libstdc++ implementation status](https://gcc.gnu.org/onlinedocs/libstdc++/manual/status.html)
