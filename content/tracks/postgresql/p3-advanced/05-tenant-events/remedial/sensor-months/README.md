# Sensor Months

Practice for *Tenant Events*. Greenhouse owners send temperatures. There is no fixture: you create everything.

| File | Kind | Task |
| --- | --- | --- |
| `schema.sql` | statements | `readings (owner_id integer, sensor text, at timestamptz, celsius numeric)`, all `NOT NULL`, **partitioned by range of `at`**, with the partitions `readings_2026_01`, `readings_2026_02` (whole months in UTC) and `readings_rest` (the default). Primary key: `owner_id`, `sensor`, `at` |
| `policy.sql` | statements | A role `grower` (no login) that may only `SELECT` from `readings`, and row-level security: it sees the rows whose `owner_id` is the setting `app.owner_id`. **No owner means no rows**, not an error |
| `drop_january.sql` | statements | Take January out of the table and delete it, without a `DELETE` |

The tests run `schema.sql` before the other two.

Watch out:

- The upper bound of a range partition is **exclusive**: January is `FROM ('2026-01-01+00') TO ('2026-02-01+00')`.
- `current_setting('app.owner_id', true)` gives NULL when it was never set and `''` after a transaction that
  set it. `nullif(..., '')::integer` turns both into NULL, and `owner_id = NULL` is not true for any row.
- A superuser ignores policies: try yours after `SET LOCAL ROLE grower;`.

Tools: `PARTITION BY RANGE (at)`, `PARTITION OF ... DEFAULT`, `ENABLE ROW LEVEL SECURITY`,
`CREATE POLICY ... FOR SELECT TO grower USING (...)`, `DETACH PARTITION`, `DROP TABLE`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
