# Storeroom

Practice for *Checkpoint 1*. Write the methods of `Room` in `storeroom.go`. The two sentinel errors,
`ShortageError` and the `Room` struct are declared. The **zero value** of `Room` must work.

| Method | Does |
| --- | --- |
| `(r *Room) Put(item string, count int) error` | Adds `count` of an item. A count below 1 is an error that wraps `ErrBadCount` |
| `(r *Room) Count(item string) int` | How many there are; 0 for an item never seen |
| `(r *Room) Take(item string, count int) error` | Removes `count` of an item. A count below 1 wraps `ErrBadCount`. An item that was **never put** wraps `ErrUnknownItem` and names the item. Too few of it is a `*ShortageError` with the item, `Want` and `Have`. On any error nothing changes |
| `(r *Room) TakeAll(items ...string) error` | Takes **one** of each item, in order. A failure does not stop the others: return `errors.Join` of the failures, or `nil` |

`(e *ShortageError) Error()` returns `"rope: want 5, have 2"`.

```go
var room storeroom.Room
room.Put("rope", 2)
err := room.Take("rope", 5)

shortage, ok := errors.AsType[*storeroom.ShortageError](err)   // ok, shortage.Have == 2
errors.Is(room.Take("kite", 1), storeroom.ErrUnknownItem)      // true
```

An item that was taken down to zero is still known: taking more is a shortage.

Tools: `fmt.Errorf` with `%w` and `%q`, pointer receivers, the `value, ok` form of a map read,
`errors.Join` (it returns `nil` when every error is `nil`).

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
