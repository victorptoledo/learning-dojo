# Zoo Badges

Practice for *Type Mechanics*: one small part for each mechanism.

## 1. `zoo.cpp`: run-time type information

The hierarchy in `zoo.hpp` is given. `Swimmer` and `Flyer` inherit **virtually** from `Animal`, and a
`Duck` is both.

- `flyers(animals)`: the `Flyer` part of every animal that has one, in order. Null pointers are
  skipped.
- `can_also_fly(swimmer)`: whether the same object is a `Flyer` too. That is a **cross-cast**: a
  `static_cast` does not compile.
- `badge(animal)`: the **exact** type: `"duck"`, `"penguin"`, or `"visitor"` for any other class, also
  for one derived from `Duck`.

## 2. `count.hpp`: template specialisation

`count_of<T>` is the number of simple values inside a `T`, at compile time:

| Type | Count |
| --- | --- |
| any other type | 1 |
| `void` | 0 |
| `T[N]`, `std::array<T, N>` | `N` times the count of `T` |
| `std::pair<A, B>` | the count of `A` plus the count of `B` |

They compose: `count_of<std::pair<int[3], std::array<bool, 2>>>` is 5. Add specialisations of
`Count`, and use `count_of` inside them, because it removes `const` first.

## 3. `rotate.hpp`: argument-dependent lookup

`rotate_left(a, b, c)` moves the values one place to the left: `1 2 3` becomes `2 3 1`. It uses two swaps.
A type may bring its own `swap` in its own namespace, and that one must be used; `int` must work too.
`std::swap(a, b)` ignores the type's own `swap`: use the two-step pattern
`using std::swap; swap(a, b);`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
