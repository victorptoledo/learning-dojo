# Swim Club

Practice for *Sales Report*. The tables are in `fixture/01_club.sql`:

```text
members  (id, name, city)
sessions (id, held_on date, pool)
visits   (member_id → members, session_id → sessions, metres; NULL when nobody measured)
```

Write one query in each file:

| File | Columns | Rows and order |
| --- | --- | --- |
| `member_visits.sql` | name, number of visits, total metres | **every** member; `0` and `0` without visits, and `0` metres when none was measured; most visits first, then name |
| `never_came.sql` | name | members without any visit, by name |
| `busy_pools.sql` | pool, number of visits, average metres rounded to 1 decimal | pools with at least 3 visits; the average leaves out visits that were not measured; by pool |

> [!WARNING]
> With a `LEFT JOIN`, `count(*)` counts 1 for a member without visits, because the row is still there. Count
> a column of the other table.

Tools: `LEFT JOIN ... ON`, `GROUP BY`, `count(column)`, `coalesce(sum(...), 0)`, `HAVING`,
`round(avg(...), 1)`, `NOT EXISTS`.

Try them with `docker run -it --rm --network none -v "${PWD}:/work" dojo-sql play` and
`\i member_visits.sql`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
