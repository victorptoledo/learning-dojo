Spam comes pasted with small changes. Find what two messages share, with a suffix array.
Write the static methods of `SuffixArray`:

| Method | Returns | Cost |
| --- | --- | --- |
| `build(s)` | the start positions of the suffixes of `s`, sorted (compared by `char`, as `String.compareTo`) | O(n log n) |
| `lcp(s, sa)` | `lcp[i]` = the length of the longest common prefix of the suffixes `sa[i - 1]` and `sa[i]`; `lcp[0] = 0` | O(n) |
| `distinctSubstrings(s)` | the number of different non-empty substrings | O(n log n) |
| `longestCommon(a, b)` | the longest string found in both; among the longest, the one that starts earliest in `a`; `""` when none. `IllegalArgumentException` if a text contains `U+0000` | O((n + m) log(n + m)) |

```java
SuffixArray.build("banana");                     // [5, 3, 1, 0, 4, 2]: a, ana, anana, banana, na, nana
SuffixArray.lcp("banana", sa);                   // [0, 1, 3, 0, 0, 2]
SuffixArray.distinctSubstrings("banana");        // 15
SuffixArray.longestCommon("banana", "cabana");   // "bana"
```

- **Build** by prefix doubling: sort the suffixes by their first `k` characters, then by `2k`,
  using the ranks of the previous round as the keys of a pair (rank of `i`, rank of `i + k`).
  Radix (counting) sort makes a round O(n); stop when all ranks differ. Sorting with
  `compareTo` on substrings is O(n² log n): it times out on 300,000 characters.
- **LCP** with Kasai's algorithm: walk the suffixes in text order; the LCP drops by at most one
  from one suffix to the next.
- **Distinct substrings**: each suffix adds its length minus what it shares with its
  neighbour in sorted order.
- **Longest common**: build one array for `a + '\u0000' + b`. The best length is the largest
  LCP of two neighbours that come from different texts. For the earliest start, look at the
  blocks of neighbours whose LCP is at least that length: two suffixes far apart in the array
  can share it too.
