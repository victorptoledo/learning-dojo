Two things a real store needs: reading a consistent past, and getting rid of old versions.

**Snapshots.** The memtable now keeps every version: `{key: [(seq, value), ...]}`, newest first,
and a flush writes them all.

| Name | Does |
| --- | --- |
| `.snapshot()` | registers and returns the current `seq` |
| `.release(snapshot)` | forgets it |
| `.get(key, snapshot=None)` | the newest version with `seq <= snapshot` (default: everything), searching the memtable then the tables as before |
| `keep_versions(versions, snapshots)` | the versions (`(seq, value)` pairs) still needed: the newest one, plus, for each snapshot, the newest one at or below it; newest first; then tombstones at the old end of that list are dropped, since nothing older is left for them to hide |
| `.compact()` | with two tables or more: merges all tables into one, keeping for each key only `keep_versions(...)` with the live snapshots; `.compactions` counts them |

> [!TIP]
> Compaction is where an LSM gets its space back and where its reads get faster, and also
> where it spends most of its disk bandwidth: the subject of the next stage.
