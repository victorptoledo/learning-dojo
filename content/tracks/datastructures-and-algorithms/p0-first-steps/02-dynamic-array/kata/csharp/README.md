# Dynamic Array (C#)

Write `DynamicArray<T>`, a growable array backed by a plain `T[]`. Do **not** use `List<T>` or
any other collection inside it: the point is to write the growth yourself.

```csharp
var list = new DynamicArray<string>(); // capacity 4, count 0
list.Add("a");
list.Add("b");                         // [a, b]
list.Insert(0, "z");                   // [z, a, b]
list[1];                               // "a"
list.RemoveLast();                     // "b", the list is [z, a]
```

## The rules

- A new array has **capacity 4** and count 0. `Capacity` is the length of the backing array.
- **Growth**: when an add finds the array full, the capacity **doubles** before the element
  goes in.
- **Shrinking**: after a removal, if `size <= capacity / 4` and the capacity is above 4, the
  capacity **halves**. Halving at a quarter, not at a half, means that adding and removing at a
  boundary cannot resize on every call.
- Reading, replacing and `RemoveAt` take an index from `0` to `Count - 1`;
  `Insert(index, value)` accepts `0` to `Count`. Any other index throws
  `ArgumentOutOfRangeException`.
- `RemoveLast()` on an empty array throws `InvalidOperationException`.
- `null` is a valid element when `T` allows it.
- The array is `IEnumerable<T>`: a `foreach` loop visits the elements from index 0, and only
  those.

## Methods

| Method | Does | Cost |
| --- | --- | --- |
| `Add(value)` | appends | amortised O(1) |
| `Insert(index, value)` | inserts, shifting the rest right | O(n) |
| `list[index]`, `list[index] = value` | reads, replaces | O(1) |
| `RemoveLast()` | removes and returns the last element | amortised O(1) |
| `RemoveAt(index)` | removes and returns, shifting the rest left | O(n) |
| `Count`, `Capacity` (properties) | | O(1) |

## What the hidden tests check

- Every method against a reference list, including bad indexes.
- After a million appends the capacity changed at most 20 times, and it is always at least the
  size.
- Shrinking happens exactly at a quarter and never goes below 4.
- Adding and removing again and again at a capacity boundary resizes at most twice.
- Three million appends followed by three million `RemoveLast` calls finish within a time limit
  that a "grow by 10 slots" array cannot meet.

> Tip: `Array.Copy(source, from, target, to, count)` shifts elements and handles overlapping
> ranges correctly. Set the freed slot to `default!` after a removal so the array does not keep
> the object alive.
