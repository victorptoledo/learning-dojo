# Light Panel

Practice for *Checkpoint 3*. Many switches send commands to one panel at the same time. Write the
functions in `lights.cpp`; the header declares everything, with the members you need.

| Name | Does |
| --- | --- |
| `describe(command)` | `"hall on"`, `"hall off"` or `"hall 40%"`. Use `std::visit`, so a new kind of command does not compile until you handle it |
| `Limit(max)::adjust(level)` | The lower of `level` and `max` |
| `Boost(by)::adjust(level)` | `level + by`, never above 100 and never below 1 |
| `Panel::add_effect(effect)` | Adds an effect after the ones already there |
| `Panel::apply(command)` | Stores the lamp's new level. `On` is 100, `Off` is 0, `Dim` is its level kept between 0 and 100. A level **above 0** then goes through every effect, in order. Called by many threads |
| `Panel::levels() const` | A copy of the level of every lamp the panel has heard of |
| `Panel::applied() const` | How many commands were applied |
| `lit(levels, at_least)` | The names of the lamps with that level or more, brightest first, names in alphabetical order on a tie |
| `apply_all(panel, commands, threads)` | Splits the commands into at most `threads` chunks (0 counts as 1), applies each chunk on its own `std::jthread`, and returns when all are done |

```cpp
dojo::Panel panel;
panel.add_effect(std::make_unique<dojo::Limit>(80));
panel.apply(dojo::On{"hall"});        // hall: 80
panel.apply(dojo::Dim{"porch", 40});  // porch: 40
dojo::lit(panel.levels(), 1);         // {"hall", "porch"}
```

One `std::mutex` guards all the members; `levels() const` locks it too.

Tools: the `overloaded` helper in `lights.cpp`, `std::clamp`, `std::scoped_lock`, `std::views::chunk`,
`std::views::filter`, `std::views::keys`. The tests run under **ThreadSanitizer**.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
