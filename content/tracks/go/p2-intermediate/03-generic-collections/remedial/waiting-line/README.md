# Waiting Line

Practice for *Generic Collections*. Write a generic queue and two functions in `line.go`.

**`Line[T any]`** is first in, first out. Its **zero value must work**.

| Method | Does |
| --- | --- |
| `Join(items ...T)` | Adds items at the end |
| `Next() (T, bool)` | Removes and returns the first item; the zero value of `T` and `false` when the line is empty |
| `Len() int` | How many wait |
| `All() iter.Seq2[int, T]` | Each position (from 0) and item, **without** removing them; stops when the loop breaks |

| Function | Does |
| --- | --- |
| `Longest[T cmp.Ordered](items ...T) (T, bool)` | The largest item; the zero value and `false` when there are none |
| `Until[T any](seq iter.Seq[T], stop func(T) bool) iter.Seq[T]` | **Lazily** yields the values before the first one that `stop` accepts, and pulls nothing after it |

```go
var line line.Line[string]
line.Join("Ada", "Alan")
name, ok := line.Next()     // "Ada", true
```

An iterator is a function that receives `yield`. When `yield` returns `false` the consumer has
stopped: return at once, because calling `yield` again panics.

Tools: `var zero T`, `for v := range seq`, `slices.All`, `cmp.Ordered` with `max` or `>`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
