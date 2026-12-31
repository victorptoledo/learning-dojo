# Text Search (TypeScript)

Five functions over strings, from the KMP prefix function to rolling hashes. Positions are
indexes of the string, so they count UTF-16 units, as `length` does.

```ts
prefixFunction("ababaca"); // [0, 0, 1, 2, 3, 0, 1]
findAll("aaaa", "aa"); // [0, 1, 2]   overlapping matches count
smallestPeriod("abcabcabc"); // 3
smallestPeriod("abcab"); // 5   no shorter block repeats exactly
countAll("banana", ["ana", "nan", "xyz"]); // Map { "ana" => 2, "nan" => 1, "xyz" => 0 }
longestRepeated("banana"); // "ana"  (at 1 and 3: occurrences may overlap)
```

## What to write

| Method | Returns |
| --- | --- |
| `prefixFunction(p)` | an array where item `i` is the length of the longest proper prefix of `p.slice(0, i + 1)` that is also a suffix of it; `[]` for `""` |
| `findAll(text, pattern)` | every start of `pattern` in `text`, **overlapping** matches included, in increasing order |
| `smallestPeriod(s)` | the smallest `p` such that `s` is its first `p` characters repeated a whole number of times (`s.length` if none is shorter); 0 for `""` |
| `countAll(text, patterns)` | a map from **every** distinct pattern to its number of (overlapping) occurrences, 0 included. All patterns must have the same length. |
| `longestRepeated(s)` | the longest substring that occurs at least twice (occurrences may overlap); among the longest, the one whose **first occurrence starts earliest**; `""` when no character repeats |

An empty pattern (in `findAll` and `countAll`) and patterns of different lengths in `countAll`
throw `RangeError`.

## How it is graded

The hidden tests compare every function with brute force on 600 small random strings over
alphabets of one to three letters (so there are many repeats and borders), then time:

- `findAll` of 1,000,000 `a`s in 4,000,000 `a`s (3,000,001 matches) and of `a…ab`: a restart at
  every position is O(n · m), even when `indexOf` does the comparing;
- `countAll` with 40,000 patterns of 300 characters, and with 40 patterns of 60,000 characters,
  in a million characters: one search per pattern, or hashing or copying each window from
  scratch, is too slow;
- `longestRepeated` on 300,000 characters and on a 150,000-character string written twice.

> Tip: for `countAll` and `longestRepeated`, roll one polynomial hash modulo a large prime (a
> `number` is exact up to 2^53, so use two primes below 2^26, one hash for each, and join the
> two into one key) and **compare the characters** whenever two hashes are equal: a collision
> then costs time, never a wrong answer.
