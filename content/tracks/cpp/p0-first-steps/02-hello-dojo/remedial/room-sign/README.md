# Room Sign

Practice for *Hello, Dojo*. A school prints a sign for each door. Write the two functions declared
in `sign.hpp`, in `sign.cpp`.

| Function | Returns |
| --- | --- |
| `std::string squeeze(std::string_view text)` | The text without white space at both ends, and with each run of white space inside replaced by **one space** |
| `std::string sign(int number, std::string_view room)` | `"[07] Blue Room"`: the number with at least two digits, then the room name after `squeeze`. A blank name becomes `Room` |

```cpp
dojo::squeeze("  Blue \t Room ");  // "Blue Room"
dojo::sign(7, " Blue   Room");     // "[07] Blue Room"
dojo::sign(112, "");               // "[112] Room"
```

One way to write `squeeze`: walk over the characters and remember whether a space is due. Add it
only when another letter comes, so there is never one at the end.

Tools: `std::isspace` from `<cctype>` (cast a `char` to `unsigned char` first), `result += c`,
`result.empty()`, and `std::format("{:02}", number)`.

The dojo also checks the compiler warnings, clang-format and clang-tidy, as in the kata.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
