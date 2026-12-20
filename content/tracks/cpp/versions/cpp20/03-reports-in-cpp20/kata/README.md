# Reports in C++20

This project is pinned to **C++20**: `CMakeLists.txt` sets `CMAKE_CXX_STANDARD 20`, and the dojo
compiles with `-std=c++20`. So `std::views::enumerate`, `zip`, `chunk`, `std::ranges::to`,
`std::string::contains` and `std::print` are not available. Write, in `report.cpp`:

1. `numbered(lines)`: one line per element, numbered from 1, as `"1. first\n2. second\n"`. An
   empty vector gives `""`.
2. `pairs(keys, values)`: `"key=value"` for each position, as long as the shorter vector.
3. `chunks(values, n)`: the values in groups of `n`, in order; the last group may be shorter.
   `n == 0` throws `std::invalid_argument`.
4. `errors(lines)`: the lines that contain `ERROR` (case matters), in order.
5. `write_summary(out, counts)`: writes `"name: count\n"` for each pair, then `"total: N\n"`, to
   the `std::FILE*` `out`.

The names and types are in `report.hpp`; do not change it.
