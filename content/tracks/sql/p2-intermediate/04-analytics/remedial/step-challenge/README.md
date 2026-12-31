# Step Challenge

Practice for *Analytics*. The tables are in `fixture/01_steps.sql`:

```text
people (id, name, team, invited_by → people; NULL for who started the challenge)
steps  (person_id → people, day, steps)       -- one row per person and day with a phone at hand
```

| File | Columns | Rows and order |
| --- | --- | --- |
| `team_podium.sql` | team, name, total steps, place | the people in place 1 or 2 of each team by total steps. Equal totals share a place and the next one is skipped (1, 1, 3). By team, place, name |
| `daily_change.sql` | name, day, steps, change, running total | every row of `steps`: the difference from the same person's **previous row** (NULL for the first), and that person's steps up to this day. By name, day |
| `invitations.sql` | name, level | Ada (level 0) and everybody who came through her invitations, directly or not. By level, name |

A window function cannot stand in `WHERE`: compute it in a CTE, then filter.

Tools: `rank() OVER (PARTITION BY ... ORDER BY ...)`, `lag(steps) OVER (...)`,
`sum(steps) OVER (PARTITION BY ... ORDER BY day)`, and `WITH RECURSIVE t AS (start UNION ALL next step)`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
