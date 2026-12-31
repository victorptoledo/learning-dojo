# Hike Log

Practice for *Log Pipeline*. A watch writes the heights of a hike, in metres, as plain text. Write the
functions declared in `hike.hpp`, in `hike.cpp`.

| Function | Returns |
| --- | --- |
| `heights(text)` | A `std::generator<int>` with each whole number of the text. Words are separated by spaces, tabs or new lines; a word that is not entirely a number that fits in an `int` is skipped. **Lazy**: it reads a word only when the loop asks for it |
| `day_totals(kilometres, per_day)` | The sum of each group of `per_day` consecutive values; the last group may be shorter. Empty when `per_day` is 0 |
| `climbs(heights)` | Each longest run of consecutive heights that go **up** at every step, when it has two or more heights |
| `names_above(peaks, metres)` | The names of the peaks higher than `metres`, each one once, in alphabetical order |

```cpp
for (const int h : dojo::heights("120 340 lost 210")) { ... }  // 120, 340, 210
dojo::day_totals(std::vector{5, 7, 3, 9, 1}, 2);               // {12, 12, 1}
dojo::climbs(std::vector{1, 4, 9, 2, 2, 6, 5});                // {{1, 4, 9}, {2, 6}}
```

Write the last three as pipelines where it reads well.

Tools: `co_yield`, `std::from_chars` (compare the returned `ptr` with the end of the word),
`std::views::chunk`, `std::views::chunk_by`, `std::views::filter`, `std::views::transform`,
`std::ranges::fold_left`, `std::ranges::to<std::vector>()`, `std::set`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
