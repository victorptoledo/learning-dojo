# Follow the Log

Practice for *A Daily Pipeline*. Asking a table every night "what is new?" has two holes: you never see a deleted row, and you miss what changed twice in between. **Change data capture** reads the log of the database instead. Each change is an event, and you follow it. Write `Replica` in `replica.py`.

A `Change` has `op`, `table`, `key`, `row` and `position`: its place in the log, a number that only grows.

| `op` | What to do |
| --- | --- |
| `r` | a row from the first complete copy (the *snapshot*) |
| `c`, `u` | a new or a changed row. `row` is the complete new row |
| `d` | the row is gone. `row` is `None` |
| `t` | the whole table was emptied. `key` and `row` are `None` |

**`apply(changes) -> int`** applies them and returns how many had an effect. The events come through a network, so they come **twice**, and sometimes in the **wrong order**. After all of them have arrived, the copy must be right:

- For each key, only the change with the highest `position` counts. So remember the position also for a **deleted** key. Otherwise a late `u` brings the dead back.
- A `t` deletes every row of the table with a smaller position, and everything that comes later with a smaller position has no effect.
- `r` and `c` and `u` do the same thing here. A `c` for a key that exists is fine.

**`rows(table) -> dict`** returns the rows by key, also `{}` for an unknown table. Nobody can change the replica with it.

**`position`** is the highest position of all changes that were given to `apply`, or 0: from here you go on after a restart.

**`forget(before)`** removes the memory of deleted keys with a position smaller than `before`: nothing so old will come any more. It returns how many. After that, changes with a smaller position than the largest `before` are **ignored** in `apply`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
