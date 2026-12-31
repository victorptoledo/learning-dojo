# Name Tag

Practice for *Hello, Dojo*. Write two functions in `tag.go`.

| Function | Returns |
| --- | --- |
| `Tag(name string, table int) string` | `"<name> (table <n>)"`. Spaces around the name are removed; a blank name becomes `Guest`. A table below 1 means that there is none yet: only the name |
| `Hide(secret string) string` | The first letter, then one `*` for each letter that follows: `"dojo"` gives `"d***"`. Letters outside ASCII count as one: `"água"` gives `"á***"`. An empty text stays empty |

```go
tag.Tag(" Ada ", 3)   // "Ada (table 3)"
tag.Tag("", 0)        // "Guest"
tag.Hide("água")      // "á***"
```

A string is bytes, and `á` takes two of them. Turn the text into `[]rune` to count letters.

Tools: `strings.TrimSpace`, `fmt.Sprintf`, `strings.Repeat`, `[]rune(text)`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
