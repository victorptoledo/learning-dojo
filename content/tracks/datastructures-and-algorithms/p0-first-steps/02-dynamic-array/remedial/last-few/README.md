# The Last Few

Practice for *Dynamic Array*. A program shows the last lines of its log. It must not remember everything, so write `LastFew<T>`, a **ring buffer**: an array with a fixed size where a new value takes the place of
the oldest one.

```java
var last = new LastFew<String>(3);
last.add("a"); last.add("b"); last.add("c");
last.add("d");          // "a" is gone
last.get(0);            // "b", the oldest that is left
last.size();            // 3
last.toList();          // [b, c, d]
```

- `new LastFew<>(capacity)`: a capacity below 1 throws `IllegalArgumentException`.
- `add(value)` is **O(1)** and moves no other value. Keep the position of the oldest value and the size.
- `get(index)` counts from the oldest value, also in O(1). An index outside `0 … size - 1` throws `IndexOutOfBoundsException`.
- `toList()` is a new list, from the oldest to the newest.

The value number `i` lives at `(oldest + i) % capacity`. That one formula is the whole structure. The storage is an `Object[]`, not a list.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
