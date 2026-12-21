# Modernize C++20 Code

`report.cpp` was written for C++20 and now builds as **C++23**. It is **correct**: the behaviour
tests pass already. Replace its C++20 workarounds with C++23, **without changing what it does**:

1. `numbered`: `std::views::enumerate` instead of the index loop.
2. `pairs`: `std::views::zip`, collected with `std::ranges::to`.
3. `chunks`: `std::views::chunk`, collected with `std::ranges::to`; `n == 0` still throws
   `std::invalid_argument`.
4. `errors`: `contains("ERROR")` instead of `find`, collected with `std::ranges::to`.
5. `write_summary`: `std::println(out, ...)` instead of `std::fputs(std::format(...))`.

No index loop (`for (std::size_t i = 0; ...)`) and no `push_back` or `emplace_back` should be
left. Tests whose names start with `Structure` read `report.cpp` to check this.
