# Where Is This Call From?

Practice for *Autocomplete*. A phone shows the place of a caller. `+55` is Brazil, but `+5521` is Rio de Janeiro: the **longest** code that the number starts with wins. Network routers choose the way of a packet with the same rule. Write
`DialCodes`, a trie of digits.

```java
var codes = new DialCodes();
codes.add("55", "Brazil");
codes.add("5521", "Rio de Janeiro");
codes.placeOf("5521987654321");   // "Rio de Janeiro"
codes.placeOf("5511987654321");   // "Brazil"
codes.placeOf("5520");            // "Brazil": 552 is on the way, but it is not a code
codes.placeOf("44207");           // null
```

| Method | What it does |
| --- | --- |
| `add(code, place)` | stores the place, or replaces the one of that code. An empty code or a character that is not `0 … 9` throws `IllegalArgumentException` |
| `placeOf(number)` | the place of the longest code that the number starts with, or `null`. Ends at the first digit without a child, and remembers the last place that it passed |
| `codesUnder(prefix)` | all codes that start with the prefix, in alphabetical order. `""` gives all |

Each node has an array of 10 children. That is why the codes come out in order without sorting.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
