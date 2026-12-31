# The Sparse Index

Practice for *Bloom Filter*. A sorted file on the disk has blocks, and each block has many entries. An index with every key would be as big as the keys. A **sparse index** knows only the **first key of each block**. That is enough: the key you want can be in one block only. Write `SortedFile`.

- `static SortedFile write(Disk disk, SortedMap<String, String> data, int perBlock)` writes the entries in order, `perBlock` in each block (the last one can have fewer), with `disk.append(entries)`. The returned object keeps only the index in memory, not the data.
- `Optional<String> get(String key)` reads **at most one** block. A key before the first block needs no read at all.
- `List<Map.Entry<String, String>> range(String from, String to)` returns the entries with `from <= key < to`, in order. It reads only blocks that can have such keys: it begins with the block where `from` would be, and never reads a block whose first key is `to` or later.
- `int indexSize()` is the number of keys in the index.

`Disk` (done) counts the reads. A read costs a thousand times more than a search in memory: use a structure that finds "the largest key that is not larger than this one" for you.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
