# Lost and Found

Practice for *Index Lab*. `fixture/01_found.sql` creates one table with 100 000 rows, in the order in which
the things were found:

```text
found (id, found_at, description, locker, returned boolean)
```

Write **four** `CREATE INDEX` statements in `indexes.sql` (and the extension that one of them needs):

| The query or rule | What the index must be like |
| --- | --- |
| `WHERE description ILIKE '%umbrella 777%'` | a trigram index: `gin (description gin_trgm_ops)` from `pg_trgm` |
| a locker holds **one** thing that was not returned; returned things can share it | unique and partial |
| `SELECT description FROM found WHERE locker = 42`, the history of a locker, answered **from the index alone** | on `locker`, with `INCLUDE` |
| `WHERE found_at >= ... AND found_at < ...` over a table that only grows | BRIN, below 100 kB |

After your file the tests run `ANALYZE` and look at the plans, at the index types and at the sizes. Change no
data.

Try it in `play`: `\i indexes.sql`, `ANALYZE;`, `EXPLAIN SELECT ...`, `\di+`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
