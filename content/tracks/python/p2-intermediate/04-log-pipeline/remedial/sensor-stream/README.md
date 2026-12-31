# Sensor Stream

Practice for *Log Pipeline*. A thermometer sends one reading per line, forever. Write three
functions in `stream.py`. Each returns an **iterator** and is lazy: it reads only as much input
as it needs for the results you ask for.

| Function | Yields |
| --- | --- |
| `readings(lines)` | A `float` per line. Lines that `float()` rejects (blank ones too) are skipped |
| `changes(values)` | The first value, then only the values that differ from the one **just before** them |
| `windows(values, size)` | A tuple of the last `size` values, for every position that has that many: `windows([1, 2, 3], 2)` gives `(1, 2)`, `(2, 3)`. A `size` below 1 raises `ValueError` **when `windows` is called**, not when the iterator is first used |

```python
list(readings(["20.5\n", "error", "", "21"]))   # [20.5, 21.0]
list(changes([1, 1, 2, 2, 1]))                  # [1, 2, 1]
list(windows([1, 2, 3, 4], 3))                  # [(1, 2, 3), (2, 3, 4)]
```

A function that contains `yield` runs none of its body until the first `next()`. That is why
`windows` needs two parts: a normal function that checks `size`, and a generator that it returns.

Tools: `yield`, `try`/`except ValueError`, `collections.deque(maxlen=...)`, an inner generator
function.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
