# One Commit

Practice for *Checkpoint 3*. A use case changes three objects. If every change goes to the database at once and the third one fails, the first two stay. A **unit of work** collects the changes and writes them together. `Item` and `Table` (a small database that can fail) are done. Write `Work`, for one table.

```java
var work = new Work(table);
Item pen = work.get(1).orElseThrow();
work.save(pen.withStock(4));
work.delete(2);
work.commit();        // now, and not before, the table changes
```

| Method | What it does |
| --- | --- |
| `get(id)` | the item, or empty. It sees the changes of this work: a saved item in its new version, and no deleted item. It reads each id **once** from the table and remembers it, also when it is not there |
| `save(item)` | notes a new or changed item. The table does not change |
| `delete(id)` | notes the deletion |
| `commit()` | writes all changes in the order of their id: `table.write(item)` or `table.remove(id)`. After that the work starts again with nothing noted and nothing remembered |

- An item that was saved without a real difference to the table is **not** written, and an id that the table does not have is not removed.
- **All or nothing**: when `write` or `remove` throws, put the rows that this commit already changed back as they were and throw the same exception. The changes stay noted, so `commit()` can be tried again.

Two changes of the same id count once, the last one wins.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
