# Dynamic Array (Go)

Write `Array[T]` in the package `dynarray`, a growable array. The built-in `append` already
grows a slice, so use a slice only as a block of **fixed length**, created with
`make([]T, capacity)`, and do **not** call `append`: the point is to write the growth yourself.

```go
list := dynarray.New[string]() // capacity 4, length 0
list.Add("a")
list.Add("b")       // [a b]
list.Insert(0, "z") // [z a b]
list.At(1)          // "a"
list.RemoveLast()   // "b", true; the list is [z a]
```

## The rules

- A new array has **capacity 4** and length 0. `Cap()` is the length of the backing slice.
- **Growth**: when an add finds the array full, the capacity **doubles** before the element
  goes in.
- **Shrinking**: after a removal, if `size <= capacity / 4` and the capacity is above 4, the
  capacity **halves**. Halving at a quarter, not at a half, means that adding and removing at a
  boundary cannot resize on every call.
- `At`, `Set` and `Remove` take an index from `0` to `Len() - 1`; `Insert(index, value)`
  accepts `0` to `Len()`. Any other index is a bug of the caller, so it **panics**, as a slice
  does.
- `RemoveLast()` on an empty array returns the zero value and `false`.
- After a removal, set the freed slot to the zero value, so the array does not keep the old
  value alive.
- `All()` returns an `iter.Seq[T]`: a `range` loop over it visits the elements from index 0,
  and only those.

## Methods

| Method | Does | Cost |
| --- | --- | --- |
| `Add(value)` | appends | amortised O(1) |
| `Insert(index, value)` | inserts, shifting the rest right | O(n) |
| `At(index)`, `Set(index, value)` | reads, replaces (returns the old value) | O(1) |
| `RemoveLast()` | removes and returns the last element | amortised O(1) |
| `Remove(index)` | removes and returns, shifting the rest left | O(n) |
| `Len()`, `Cap()` | | O(1) |

## What the hidden tests check

- Every method against a reference list, including bad indexes.
- After a million appends the capacity changed at most 20 times, and it is always at least the
  size.
- Shrinking happens exactly at a quarter and never goes below 4.
- Adding and removing again and again at a capacity boundary resizes at most twice.
- Three million appends followed by three million `RemoveLast` calls finish within a time limit
  that a "grow by 10 slots" array cannot meet.

> Tip: `copy(dst, src)` shifts elements and handles overlapping ranges correctly:
> `copy(slots[i+1:], slots[i:length])` makes room at `i`.
