# Compaction

Practice for *Storage Engine*. An LSM database never changes a file. A new value goes to a new file, and a deletion is a note called a **tombstone**. After a while a key is in ten files, and somebody has to clean up. That is **compaction**. Write `Compaction`.

An `Entry(String key, String value)` with the value `null` is a tombstone. A **run** is a sorted list of entries in which each key is there at most once. The runs come in a list, **the newest first**.

| Method | What it does |
| --- | --- |
| `static Iterator<Entry> merge(List<? extends Iterator<Entry>> runs, boolean lastLevel)` | one sorted stream in which each key is there once, with its **newest** entry |
| `static Optional<String> get(List<List<Entry>> runs, String key)` | the newest value, with a binary search in each run. It stops at the first run that knows the key: a tombstone there means empty, even when an older run has a value |

About `merge`:

- With `lastLevel` the tombstones disappear. Without it they **must stay**, because an even older file below may still have the key: without the note, the deleted value would come back.
- The files are much larger than the memory. So merge is **lazy**: it takes one entry of each run at a time, and it never holds more than one waiting entry per run. A `PriorityQueue` with the key and the age of the run does the work.
- `next()` at the end throws `NoSuchElementException`. `hasNext()` can be called many times.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
