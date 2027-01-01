# Text Search (C#)

Five functions over strings, from the KMP prefix function to rolling hashes. Positions are
`char` indexes of the `string`, and characters are compared by their value, never by the rules
of a culture.

```csharp
TextSearch.PrefixFunction("ababaca");              // [0, 0, 1, 2, 3, 0, 1]
TextSearch.FindAll("aaaa", "aa");                  // [0, 1, 2]   overlapping matches count
TextSearch.SmallestPeriod("abcabcabc");            // 3
TextSearch.SmallestPeriod("abcab");                // 5   no shorter block repeats exactly
TextSearch.CountAll("banana", ["ana", "nan", "xyz"]);  // { ana: 2, nan: 1, xyz: 0 }
TextSearch.LongestRepeated("banana");              // "ana"  (at 1 and 3: occurrences may overlap)
```

## What to write

| Method | Returns |
| --- | --- |
| `PrefixFunction(p)` | an array where item `i` is the length of the longest proper prefix of `p[..(i + 1)]` that is also a suffix of it; an empty array for `""` |
| `FindAll(text, pattern)` | every start of `pattern` in `text`, **overlapping** matches included, in increasing order |
| `SmallestPeriod(s)` | the smallest `p` such that `s` is its first `p` characters repeated a whole number of times (`s.Length` if none is shorter); 0 for `""` |
| `CountAll(text, patterns)` | a map from **every** distinct pattern to its number of (overlapping) occurrences, 0 included. All patterns must have the same length. |
| `LongestRepeated(s)` | the longest substring that occurs at least twice (occurrences may overlap); among the longest, the one whose **first occurrence starts earliest**; `""` when no character repeats |

`null` arguments, an empty pattern (in `FindAll` and `CountAll`) and patterns of different
lengths in `CountAll` throw `ArgumentException` (or a subclass).

## How it is graded

The hidden tests compare every function with brute force on 600 small random strings over
alphabets of one to three letters (so there are many repeats and borders), then time:

- `FindAll` of 1,000,000 `a`s in 4,000,000 `a`s (3,000,001 matches) and of `a…ab`: a restart at
  every position is O(n · m), even when `IndexOf` compares many characters at a time;
- `CountAll` with 40,000 patterns of 300 characters, and with 40 patterns of 60,000 characters,
  in a million characters: one search per pattern, or hashing or copying each window from
  scratch, is too slow;
- `LongestRepeated` on 300,000 characters and on a 150,000-character string written twice.

> Tip: for `CountAll` and `LongestRepeated`, roll one polynomial hash modulo a large prime
> (`2^61 - 1` with `Math.BigMul`, or two 31-bit primes) and **compare the characters** whenever
> two hashes are equal: a collision then costs time, never a wrong answer.
