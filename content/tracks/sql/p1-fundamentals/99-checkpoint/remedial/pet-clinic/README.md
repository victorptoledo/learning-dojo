# Pet Clinic

Practice for *Checkpoint 1*. The tables are in `fixture/01_clinic.sql`:

```text
owners    (id, name)
pets      (id, owner_id → owners, name, species)
visits    (id, pet_id → pets, seen_on, price, paid_on; NULL until it is paid)
reminders (owner_id → owners, primary key; amount)
```

"Today" is **2026-11-15** in every file: write `DATE '2026-11-15'`.

| File | Kind | Task |
| --- | --- | --- |
| `last_seen.sql` | query | Every pet: its name, its owner's name and the date of its latest visit (NULL when it was never seen). By owner, then pet |
| `debts.sql` | query | Every owner: name and the sum of the prices that are not paid, `0` when nothing is. Highest debt first, then name |
| `reminders.sql` | statements | Put one row in `reminders` for each owner whose unpaid visits **older than 30 days** add up to more than 0, with that sum. An owner who already has a reminder gets the new amount |
| `payment.sql` | statement | Owner 2 pays everything today: set `paid_on` of the unpaid visits of all their pets. Visits that are paid keep their date |

A visit is older than 30 days when `seen_on < DATE '2026-11-15' - 30`.

Tools: `LEFT JOIN`, `max`, `coalesce`, `paid_on IS NULL` (never `= NULL`),
`INSERT INTO ... SELECT ... GROUP BY`, `ON CONFLICT (owner_id) DO UPDATE SET amount = excluded.amount`,
`UPDATE ... WHERE pet_id IN (SELECT ...)`.

In `play`, wrap the last two files in `BEGIN;` ... `ROLLBACK;` to try them more than once.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
