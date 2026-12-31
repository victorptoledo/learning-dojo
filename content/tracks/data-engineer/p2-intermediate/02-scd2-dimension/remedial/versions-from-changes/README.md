# Versions From Changes

Practice for *A Type 2 Customer Dimension*. That job added one night to a history. Sometimes you need the **whole** history at once: the dimension is broken, and you still have the log of the source.

```text
plan_changes (change_id, member_id, plan text, price_cents int, changed_at date)
visits       (visit_id, member_id, visited_at date)
```

**`history.sql`** returns `member_id, plan, price_cents, valid_from, valid_to, is_current`, sorted by `member_id, valid_from`:

- one row for each version. It is valid from its day until **before** the day of the next version. The last one ends at `9999-12-31` and is current;
- several changes on the same day: only the **last** one counts (the highest `change_id`);
- when nothing has changed compared with the version before (the plan and the price are the same, and `NULL` is the same as `NULL`), there is **no** new version. Check this after the rule for the same day: `basic` → `pro` → `basic` in one day is no change;
- a plan that comes back later is a new version: `basic`, `pro`, `basic` are three rows.

**`visits_by_plan.sql`** returns `plan, visits`: how many visits there were **with the plan of that day**, sorted by the number, the highest first, then by `plan`. A visit before the first plan of a member, or of somebody without any plan, counts for the plan `none`. A `plan` that is `NULL` in the log means that the member has paused: this counts
for `none` too.

You can write the history into the second query again, as a `WITH`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
