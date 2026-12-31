# Bird Count

Practice for *Word Stats*. A walker writes down each bird they see. Write three functions in
`birds.go`. `Sighting` is already declared.

| Function | Returns |
| --- | --- |
| `Rank(birds []string) []Sighting` | Each different bird and how often it was seen, most seen first; equal counts in alphabetical order |
| `Runs(birds []string) []Sighting` | **Neighbours** that are equal packed together, in order: `robin robin owl robin` is robin 2, owl 1, robin 1 |
| `Without(birds []string, name string) []string` | A **new** slice with every other bird, in order. `birds` must not change |

```go
seen := []string{"robin", "robin", "owl", "robin", "crow"}
birds.Rank(seen)             // [{robin 3} {crow 1} {owl 1}]
birds.Runs(seen)             // [{robin 2} {owl 1} {robin 1} {crow 1}]
birds.Without(seen, "robin") // [owl crow]
```

Take care in `Without`: `append(birds[:0], ...)` and `slices.Delete` write into the array of the
caller.

Tools: a `map[string]int`, `slices.SortFunc` with `cmp.Or` and `cmp.Compare`, `append`, and
`runs[len(runs)-1].Count++` to change the last element in place.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
