Add `checkMigrations(initial, releases)`: during a deploy, the previous release's code still
runs against the new schema, so each migration must be safe for it.

A schema is a set of `table.column` names, starting with `initial`. Each `Release` has
`version`, `steps` (applied in order), `reads` (the columns its code reads) and `inserts` (the
tables its code inserts into). For each release, apply each step, then check its reads. The
previous release is the one before it in the list (none for the first).

| Step | Problems |
| --- | --- |
| `addColumn` | `v1: orders.id already exists`; with `notNull` and no `hasDefault`, while the previous release inserts into the table: `v2: adds orders.currency NOT NULL without a default while v1 inserts into orders` |
| `dropColumn` | `v1: orders.ghost does not exist` (skip the step); a column the previous release reads: `v2: drops orders.note while v1 still reads it` |
| `renameColumn` (`to`) | the same as a drop, with `renames` |

After the steps, every column the release reads must exist: `v2: reads orders.discount, which
does not exist`.

> [!TIP]
> The safe way to rename is three releases: add the new column and write both, move the reads,
> then drop the old one. The checker turns that discipline into a test.
