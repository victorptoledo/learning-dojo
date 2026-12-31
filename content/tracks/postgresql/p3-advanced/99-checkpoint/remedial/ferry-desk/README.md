# Ferry Desk

Practice for *Checkpoint 3*. `fixture/01_ferries.sql` creates:

```text
passes     (id, email, line, active)          -- season passes
closures   (id, line, period tstzrange)       -- 20 000 periods in which a line did not run
```

| File | Kind | Task |
| --- | --- | --- |
| `crossings.sql` | statements | `crossings (line text, departs_at timestamptz, seats integer)`, all `NOT NULL`, **partitioned by list of `line`**: `crossings_north` for `north`, `crossings_south` for `south` **and** `island`. No default partition. Primary key: `line`, `departs_at` |
| `indexes.sql` | statements | (1) A person has at most **one active** pass for each line, whatever the case of the email. (2) `WHERE period @> timestamptz '...'` on `closures` uses an index |
| `public_api.sql` | statements | A role `web` (no login) that reads **no table**. It may only call `has_pass(p_email text, p_line text) RETURNS boolean`: true when there is an active pass, ignoring the case of the email. Nobody else may call it |

`has_pass` needs the rights of its **owner** (`SECURITY DEFINER`), so a caller must not be able to trick it: give
it `SET search_path = ''` and write `public.passes`. A temporary table called `passes` then changes nothing.

Tools: `PARTITION BY LIST (line)`, `FOR VALUES IN ('a', 'b')`, `CREATE UNIQUE INDEX ... (lower(email), line)
WHERE active`, `USING gist (period)`, `REVOKE EXECUTE ON FUNCTION ... FROM PUBLIC` (a new function is open to
everybody).

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
