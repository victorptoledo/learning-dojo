# Shopping List

Practice for *Checkpoint 2*. A list has one item per line, `QUANTITY NAME`, such as `2 olive oil`.
Write `shopping.go`. The types are declared.

| Function or method | Does |
| --- | --- |
| `Read(r io.Reader) ([]Item, error)` | One item per line; blank lines are skipped and spaces around are removed. The quantity is a whole number of at least 1 and the name is the rest of the line, not empty. The **first** bad line stops the reading: return `nil` and an error that starts with `"line N: "` (lines count from 1). An error from the reader is returned wrapped |
| `RuleFunc.Keep` | Calls the function, so that any `func(Item) bool` can be a `Rule` |
| `AtLeast.Keep` | `AtLeast(3)` keeps the items with a quantity of 3 or more |
| `Choose(items []Item, rules ...Rule) []Item` | The items that **every** rule keeps, in order; all of them without rules |
| `Total[T any](items []T, value func(T) int) int` | The sum of `value` over the items of any type |
| `Print(w io.Writer, items []Item) error` | One line per item, `"2 x olive oil\n"`. Stop at the first write error and return it wrapped |

```go
items, err := shopping.Read(file)
big := shopping.Choose(items, shopping.AtLeast(3))
shopping.Print(os.Stdout, big)
```

`Rule` has one method. A type satisfies it by having that method; nobody declares it.

Tools: `bufio.Scanner` **and its `Err()`** after the loop, `strings.Cut`, `strconv.Atoi`,
`fmt.Fprintf`, `%w`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
