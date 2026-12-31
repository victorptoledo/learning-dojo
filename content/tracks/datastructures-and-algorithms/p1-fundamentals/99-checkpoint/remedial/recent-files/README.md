# Recent Files

Practice for *Checkpoint 1*. An editor keeps the last files open in memory. When there is no more room, the file that nobody used for the longest time goes. This is an **LRU cache** (least recently used). Write
`RecentFiles`.

```java
var recent = new RecentFiles(2);
recent.put("a.txt", "A");
recent.put("b.txt", "B");
recent.get("a.txt");        // "A": now a.txt was used last
recent.put("c.txt", "C");   // no room: b.txt goes
recent.get("b.txt");        // null
recent.names();             // [c.txt, a.txt]
```

| Method | What it does |
| --- | --- |
| `new RecentFiles(capacity)` | a capacity below 1 throws `IllegalArgumentException` |
| `get(name)` | the text, or `null`. The file becomes the last used one |
| `put(name, text)` | adds or replaces the file, which becomes the last used one. If there are too many files now, the one used longest ago goes |
| `names()` | the names, the last used first |

`get` and `put` must be **O(1)**. No single structure can do that. A `HashMap` finds a file at once, but has no order. A **doubly linked list** has an order and can move a node to the front in a few steps, but cannot find it. So use both: the map
goes from the name to the **node** of the list.

Write the list yourself: do not use `LinkedHashMap`. Two fixed nodes, one before the first and one after the last file, save you every `if (… == null)`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
