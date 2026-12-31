# Dynamic Array (Python)

Write `DynamicArray[T]`, a growable array. A Python `list` already grows by itself, so use one
only as a block of **fixed length**, created with `[None] * capacity`: do **not** call
`append`, `insert`, `pop` or `extend` on it. The point is to write the growth yourself.

```python
letters = DynamicArray[str]()  # capacity 4, size 0
letters.append("a")
letters.append("b")  # [a, b]
letters.insert(0, "z")  # [z, a, b]
letters[1]  # "a"
letters.pop()  # "b", the array is [z, a]
```

## The rules

- A new array has **capacity 4** and size 0. The property `capacity` is the length of the
  backing list.
- **Growth**: when an add finds the array full, the capacity **doubles** before the element
  goes in.
- **Shrinking**: after a removal, if `size <= capacity / 4` and the capacity is above 4, the
  capacity **halves**. Halving at a quarter, not at a half, means that adding and removing at a
  boundary cannot resize on every call.
- Reading, replacing and `pop(index)` take an index from `0` to `size - 1`;
  `insert(index, value)` accepts `0` to `size`. Any other index raises `IndexError`, also a
  negative one: this array does not count from the end.
- `pop()` on an empty array raises `IndexError`.
- `None` is a valid element.
- The array is iterable: a `for` loop visits the elements from index 0, and only those.

## Methods

| Method | Does | Cost |
| --- | --- | --- |
| `append(value)` | appends | amortised O(1) |
| `insert(index, value)` | inserts, shifting the rest right | O(n) |
| `array[index]`, `array[index] = value` | reads, replaces | O(1) |
| `pop()` | removes and returns the last element | amortised O(1) |
| `pop(index)` | removes and returns, shifting the rest left | O(n) |
| `len(array)`, `capacity` | | O(1) |

## What the hidden tests check

- Every method against a reference list, including bad indexes.
- After a million appends the capacity changed at most 20 times, and it is always at least the
  size.
- Shrinking happens exactly at a quarter and never goes below 4.
- Adding and removing again and again at a capacity boundary resizes at most twice.
- A million appends followed by a million `pop()` calls finish within a time limit that a "grow
  by 10 slots" array cannot meet.

> Tip: a slice assignment of the same length, such as
> `slots[i + 1 : size + 1] = slots[i:size]`, shifts elements without changing the length of the
> list. Set the freed slot to `None` after a removal so the array does not keep the object
> alive.
