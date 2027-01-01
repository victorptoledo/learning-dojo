# Autocomplete (C#)

A search box suggests completions as you type: "ca" → "cat", "car", "card". Write
`Autocomplete`, a **trie** (prefix tree) where each node is one character, each word ends at a
node, and every node knows how many words are below it. Do not keep a plain list of words and
scan it: the hidden tests store 200,000 words and run 200,000 prefix queries.

```csharp
var ac = new Autocomplete();
ac.Add("card");
ac.Add("care", 3);           // searched 3 times
ac.Add("cat", 5);
ac.Add("car", 3);
ac.CountWithPrefix("car");   // 3: car, card, care
ac.Suggest("ca", 3);         // [cat, car, care]   (5, then 3 and 3 alphabetically)
ac.Remove("card");           // true
ac.NodeCount;                // 5: c, a, r, e, t
```

## Methods

| Method | Does |
| --- | --- |
| `Add(word)` | adds one search of the word (frequency + 1) |
| `Add(word, times)` | adds `times` searches; `times < 1` throws `ArgumentException` (or a subclass) |
| `Frequency(word)` | how often it was added, 0 if absent |
| `Contains(word)` | whether it is stored |
| `Count` (property) | the number of distinct words |
| `CountWithPrefix(prefix)` | distinct words starting with the prefix, in **O(prefix length)**; `""` counts all |
| `Suggest(prefix, k)` | at most `k` words starting with the prefix: highest frequency first, ties in alphabetical order (`StringComparer.Ordinal`) |
| `Remove(word)` | removes the word completely and **prunes** nodes that no longer lead to any word; `false` if it was absent |
| `nodeCount` (property) | the number of nodes, not counting the root |

A `null` or empty word throws `ArgumentException` (or a subclass) in `Add` and `Remove`. So
does a `null` prefix, and `k < 0`.

## Hints for the shape

- A node holds a `Dictionary<char, Node>`, a `long` frequency (0 when no word ends here) and
  the count `words` (the distinct words that end in this node's subtree, itself included).
- `Add` walks or creates the path; only when the word is **new** does it add 1 to `words` along
  the path.
- `CountWithPrefix` walks the prefix and reads `words`: that is what makes it O(prefix length).
- `Suggest` walks the prefix, then visits the subtree and keeps the best `k` in a small heap
  (or collects them and sorts, when the subtree is small).
- `Remove` walks the path, subtracts 1 from `words` along it, and drops the first child whose
  `words` becomes 0: everything below it is gone too.
