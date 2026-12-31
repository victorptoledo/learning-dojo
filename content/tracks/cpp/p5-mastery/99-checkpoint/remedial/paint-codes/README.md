# Paint Codes

Practice for the *Final Exam*. Write the two `constexpr` functions in `paint.hpp` and the rest in
`paint.cpp`.

## At compile time

| Function | Does |
| --- | --- |
| `parse_color(text)` | `"#ff8000"` as a `Color`; hexadecimal digits in upper or lower case. `std::nullopt` for any other text |
| `greys<N>()` | A `std::array` of `N` greys, `N >= 2`, from black to white: the grey at `i` is `255 * i / (N - 1)` in all three parts, rounded down |

Both must work in a `constexpr` variable.

## `Palette`

| Member | Does |
| --- | --- |
| `define(name, color)` | Adds a colour. `std::invalid_argument` for an empty name or one that is already defined |
| `find(name) const noexcept` | A pointer to the colour, or `nullptr`. **No allocation**, even for a long name: do not build a `std::string` from the `std::string_view`. The member's `std::less<>` lets the map compare them directly |

## The C interface (`paint_c.hpp`)

A C program cannot catch an exception, so **none may leave** these functions.

| Function | Does |
| --- | --- |
| `paint_new()`, `paint_free(p)` | A new palette, or `NULL` when memory runs out; `paint_free(NULL)` is fine |
| `paint_define(p, name, code)` | `PAINT_INVALID` for a null pointer, a bad code, or a name that `define` refuses; `PAINT_NO_MEMORY` when an allocation fails |
| `paint_find(p, name, rgb)` | Writes the three parts into `rgb[0..2]`. `PAINT_NOT_FOUND` for an unknown name, `PAINT_INVALID` for a null pointer |

Tools: `new (std::nothrow)`, or a `try` block that catches `std::bad_alloc` first, then
`std::invalid_argument`, then everything else.

The tests replace the global `operator new`, to count allocations and to make one fail on purpose.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
