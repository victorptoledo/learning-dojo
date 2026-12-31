# Equipment Loans

Practice for *Checkpoint 1*. A club lends tents and boats. `fixture/01_loans.sql` creates:

```text
items (id, name, tags text[])
loans (id, item_id → items, borrower, period daterange)     -- [first day, day it is back)
```

| File | Kind | Task |
| --- | --- | --- |
| `rules.sql` | statements | (1) A domain `borrower_name`: text that is not empty after `trim`; use it for `loans.borrower`. (2) **No item is lent twice on the same day**: an exclusion constraint |
| `free_items.sql` | query | The items tagged `water` that nobody has on any day from 2026-07-10 to 2026-07-12, both included: `id`, `name`, by id |
| `days_lent.sql` | query | Every item with the number of days it was lent: `name`, `days` (`0` without loans), most first, then name |
| `role.sql` | statements | A role `kiosk` that can log in, whose sessions start with `statement_timeout = '3s'` |

The data already follows the rules. A period that ends on the day another begins does not overlap it.

Tools: `CREATE DOMAIN ... CHECK (trim(VALUE) <> '')`, `CREATE EXTENSION IF NOT EXISTS btree_gist`,
`EXCLUDE USING gist (item_id WITH =, period WITH &&)`, `tags @> ARRAY['water']`,
`daterange('2026-07-10', '2026-07-12', '[]')`, `upper(period) - lower(period)`, `ALTER ROLE ... SET`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
