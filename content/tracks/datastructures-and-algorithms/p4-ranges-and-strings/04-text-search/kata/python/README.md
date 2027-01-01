# Text Search (Python)

Five functions over strings, from the KMP prefix function to rolling hashes. Positions are
indexes of the `str`, so they count characters (code points).

```python
prefix_function("ababaca")  # [0, 0, 1, 2, 3, 0, 1]
find_all("aaaa", "aa")  # [0, 1, 2]   overlapping matches count
smallest_period("abcabcabc")  # 3
smallest_period("abcab")  # 5   no shorter block repeats exactly
count_all("banana", ["ana", "nan", "xyz"])  # {"ana": 2, "nan": 1, "xyz": 0}
longest_repeated("banana")  # "ana"  (at 1 and 3: occurrences may overlap)
```

## What to write

| Method | Returns |
| --- | --- |
| `prefix_function(p)` | a list where item `i` is the length of the longest proper prefix of `p[:i + 1]` that is also a suffix of it; `[]` for `""` |
| `find_all(text, pattern)` | every start of `pattern` in `text`, **overlapping** matches included, in increasing order |
| `smallest_period(s)` | the smallest `p` such that `s` is its first `p` characters repeated a whole number of times (`len(s)` if none is shorter); 0 for `""` |
| `count_all(text, patterns)` | a map from **every** distinct pattern to its number of (overlapping) occurrences, 0 included. All patterns must have the same length. |
| `longest_repeated(s)` | the longest substring that occurs at least twice (occurrences may overlap); among the longest, the one whose **first occurrence starts earliest**; `""` when no character repeats |

An empty pattern (in `find_all` and `count_all`) and patterns of different lengths in
`count_all` raise `ValueError`.

## How it is graded

The hidden tests compare every function with brute force on 600 small random strings over
alphabets of one to three letters (so there are many repeats and borders), then time:

- `find_all` of 500,000 `a`s in 1,500,000 `a`s (1,000,001 matches) and of `a…ab`: a restart at
  every position is O(n · m), even when `str.find` or `startswith` does the comparing;
- `count_all` with 20,000 patterns of 300 characters, and with 10 patterns of 100,000
  characters, in 400,000 characters: one search per pattern, or hashing or copying each window
  from scratch, is too slow;
- `longest_repeated` on 100,000 characters and on a 50,000-character string written twice.

> Tip: for `count_all` and `longest_repeated`, roll one polynomial hash modulo a large prime
> (`2**61 - 1` works well: `int` never overflows) and **compare the characters** whenever two
> hashes are equal: a collision then costs time, never a wrong answer.
