# Tray Stack

Practice for *Generic Code*. Everything is a template, so it all lives in the header `trays.hpp`.

| Name | What it is |
| --- | --- |
| `concept Sized<T>` | True when a `const T` has a member `size()` whose result converts to `std::size_t` |
| `total_size(range)` | The sum of the sizes of a range of `Sized` elements, 0 when empty. A range of `int` must not be a valid call: the constraint uses `Sized` |
| `all_equal(range, proj = {})` | Whether `std::invoke(proj, element)` is the same for every element. `true` for an empty range and for one element |
| `FixedStack<T, N>` | A stack of at most `N` values |

```cpp
dojo::total_size(std::vector<std::string>{"tea", "cake"});  // 7
dojo::all_equal(guests, &Guest::table);                      // a member pointer is a projection
```

`FixedStack` stores its values in a `std::array<std::optional<T>, N>` and never allocates by itself:

| Member | Does |
| --- | --- |
| `push(value)` | Puts the value on top; `false` when the stack is full |
| `pop()` | Removes the top value and returns it, or nothing when empty. The slot must become empty, so whatever the value owned is not kept alive |
| `top()` | A reference to the top value; `std::out_of_range` when empty |
| `size()`, `capacity()` | `capacity()` is `static constexpr` |

It must work with move-only types such as `std::unique_ptr<int>`: move values in and out.

Tools: `requires(const T& t) { { t.size() } -> std::convertible_to<std::size_t>; }`,
`std::ranges::range_value_t<R>`, `std::invoke`, `std::exchange(slot, std::nullopt)`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
