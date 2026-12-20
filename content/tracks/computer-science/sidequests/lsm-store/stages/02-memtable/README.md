Add the tree itself.

| Name | Does |
| --- | --- |
| `LSM(memtable_limit=4, block_size=64)` | `.seq` (0), `.memtable` (`{key: (seq, value)}`), `.tables` (newest first), `.flushes` |
| `.put(key, value)`, `.delete(key)` | the next `seq`, written to the memtable (a delete writes `None`); when the memtable reaches `memtable_limit` keys, flush |
| `.flush()` | writes the memtable as a new table (in front of the list) and empties it; an empty memtable does nothing |
| `.get(key)` | the memtable, then each table newest to oldest: the first version found wins; a tombstone means `None` |
| `.scan(start=None, end=None)` | the live `(key, value)` pairs with `start <= key < end`, sorted: the newest version of each key over the memtable and every table, tombstones left out |

> [!NOTE]
> Every write is a memory write; a flush is one sequential file write. No file is ever
> changed after it is written, which is why LSMs suit SSDs and object stores.
