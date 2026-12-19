Find every banned word in a text in one pass. `Match(start, word)` is given; write
`WordFilter`.

```java
var filter = new WordFilter(List.of("he", "she", "his", "hers"));
filter.findAll("ushers");     // [Match[start=1, word=she], Match[start=2, word=he], Match[start=2, word=hers]]
filter.containsAny("this");   // true ("his")
```

| Member | Does |
| --- | --- |
| `WordFilter(words)` | `IllegalArgumentException` for a `null` collection or a `null` or empty word. Duplicates count once. |
| `findAll(text)` | every occurrence of every word, overlapping and nested ones included, sorted by start, then by length (shorter first). `IllegalArgumentException` for `null`. |
| `containsAny(text)` | whether `findAll` would find anything, without building the list |

Matching ignores the case of `A`-`Z` only (`É` is not `é`), and the word in a `Match` is the
lower-case form.

**Cost.** Building is linear in the total length of the words; a search is linear in the
text plus the number of matches: 5,000 words over 2 million characters in well under a second.

**Aho-Corasick** is a trie of the words plus two links per node, computed breadth-first:
the *failure link* points at the longest proper suffix of the node's string that is also in
the trie (what KMP's prefix function does for one pattern), and the *output link* at the
nearest node on the failure chain that ends a word. Walking the text, follow failure links
until a child matches; at each position, report the node's word and every word on its output
chain.
