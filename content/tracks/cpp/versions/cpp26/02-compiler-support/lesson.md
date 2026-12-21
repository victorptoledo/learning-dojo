# Using C++26 Today: Compiler Support

C++26 was finished by the committee in March 2026, but compilers implement a standard feature by
feature, and at different speeds. This lesson shows what GCC 16 and Clang support in December
2026, how to turn it on, and how to use C++26 in a project that must still build as C++23. It
relies on the previous lesson and on C++ in Production (Mastery).

## Where to look

- **GCC**: [C++ Standards Support in GCC](https://gcc.gnu.org/projects/cxx-status.html) for the
  language, and the libstdc++ status page for the library.
- **Clang**: [C++ Support in Clang](https://clang.llvm.org/cxx_status.html).
- **cppreference**: the compiler support tables, which also cover MSVC and other compilers.
- **The compiler itself**: feature-test macros, the final word for the version you have.

## GCC 16, the compiler of this track

`-std=c++26` turns on everything below except reflection, which also needs `-freflection`.

| Feature | GCC 16 | Macro |
| --- | --- | --- |
| Reflection, `template for` | Yes, with `-freflection` | `__cpp_impl_reflection`, `__cpp_expansion_statements` |
| Contracts | Yes; link with `-lstdc++exp` | `__cpp_contracts` |
| Pack indexing, `= delete("reason")`, `#embed` | Yes (since GCC 15) | `__cpp_pack_indexing` |
| Structured binding packs, `constexpr` exceptions | Yes | `__cpp_structured_bindings`, `__cpp_constexpr_exceptions` |
| `std::inplace_vector`, `std::function_ref`, `std::views::concat` | Yes | `__cpp_lib_inplace_vector` |
| `std::execution`, `std::simd`, `std::hive`, `<linalg>`, hazard pointers, RCU | Not yet | `__cpp_lib_senders` and others are undefined |

Contracts are enforced by default (a violation prints the condition and terminates); choose
another semantic with `-fcontract-evaluation-semantic=ignore`, `observe`, `enforce` or
`quick_enforce`.

```bash
g++ -std=c++26 -freflection main.cpp -o main -lstdc++exp
```

## Clang

Clang's status page (December 2026) lists pack indexing, `= delete("reason")`, structured
binding packs and `#embed` as done, expansion statements as partial, and contracts and reflection
as not implemented. Code that uses those two builds only with GCC for now.

## Adopting C++26 in a C++23 project

Keep the C++23 build and add a C++26 job. Guard new code with feature-test macros, which
`<version>` defines:

```cpp
#include <version>

#if defined(__cpp_impl_reflection)
// the reflection version
#else
// the C++23 version
#endif
```

Keep C++26 out of public headers until every compiler you support has it, and expect small
changes, mostly to contracts, until the ISO standard is published.

## Further reading

- [C++ Standards Support in GCC](https://gcc.gnu.org/projects/cxx-status.html)
- [C++ Support in Clang](https://clang.llvm.org/cxx_status.html)
- [Feature testing (cppreference)](https://en.cppreference.com/w/cpp/feature_test)
