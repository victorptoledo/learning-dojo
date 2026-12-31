# Quiz Night

Practice for *Word Stats*. Write the four functions declared in `quiz.hpp`, in `quiz.cpp`.

| Function | Returns |
| --- | --- |
| `split(line, separator)` | The parts between the separators, in order, without spaces at both ends of each part. Empty parts are **kept**: `"a,,b"` has three, and `""` has one |
| `totals(answers)` | A `std::map` from each team to the sum of its points |
| `podium(answers, n)` | The names of the `n` teams with the most points, best first; equal totals in alphabetical order. Fewer when there are fewer teams |
| `repeated(names)` | Each name that appears more than once, one time each, in the order of its **second** appearance |

```cpp
dojo::split("owls; 5 ;;foxes", ';');  // {"owls", "5", "", "foxes"}
const std::vector<dojo::Answer> answers{{"owls", 5}, {"foxes", 7}, {"owls", 2}, {"bats", 1}};
dojo::totals(answers);                // {bats: 1, foxes: 7, owls: 7}
dojo::podium(answers, 2);             // {"foxes", "owls"}
dojo::repeated({"a", "b", "b", "a", "b"});  // {"b", "a"}
```

Tools: `line.find(separator)` and `line.substr(...)`, `std::map` and its `operator[]`,
`for (const auto& [team, points] : totals)`, `std::ranges::sort` with a lambda, `std::map` or
`std::unordered_map` to count while you walk.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
