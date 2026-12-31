# Tidy Heap

Practice for *Allocation Budget*. Two classes work, but they treat the heap badly. Fix them without
changing their methods.

## 1. `ScoreLine.sum(line)`: allocate nothing

It adds up a line of scores, `"12,7,30"` → 49, millions of times a day.

- Each score is one or more digits, and a comma separates two scores.
- Anything else gives `-1`: an empty line, an empty part (`"1,,2"`, `"1,"`), a space, a sign, or a sum
  that does not fit in a `long`.

The version you get makes an array and a `String` for each score, and an exception for a bad one. The
hidden test warms the method up, calls it 200,000 times and reads how many bytes the thread allocated. The
budget is **zero** (under 8 bytes for each call, for noise).

Walk over the characters with `line.charAt(i)`. Build each number digit by digit, and check that it fits
**before** you multiply and add. Remember whether the current part has a digit yet.

## 2. `Pile<T>`: a memory leak

A stack on an array. After `pop()` the value is outside, but the array **still points to it**, so the garbage
collector cannot free it while the pile lives. `clear()` has the same problem. Fix both.

The hidden tests keep a `WeakReference` to each value, run the garbage collector, and expect it to be empty.
The behaviour must stay the same: last in, first out; `pop()` on an empty pile returns `null`.

> [!TIP]
> `Long.MAX_VALUE / 10` is the largest number that you can multiply by 10. `Arrays.fill(array, from, to,
> null)` clears many places.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
