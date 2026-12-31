# Guest List

Practice for the *Final Exam*. `fixture/01_party.sql` creates what a party planner left behind:

```text
dishes  (id, name)
guests  (id, name, dish_ids text)     dish_ids: '2, 3', typed by hand
invoices (guest_id → guests, month date, amount)   UNIQUE (guest_id, month)
visits  (guest_id → guests, came_on date)
find_guests(term text) → TABLE (id, name)          builds its SQL by pasting term in
```

Each file is tested on its own.

**1. `migrate.sql`**: a list in a text column cannot have a foreign key. Create
`choices (guest_id, dish_id)`, both required, with a foreign key each and no pair twice. Fill it from
`dish_ids`: ignore spaces and empty pieces (`' 3,,1 '`), keep a repeated dish once (`'1,1'`) and drop ids of
dishes that do not exist. Then drop the column `guests.dish_ids`.

**2. `bill.sql`**: one statement that bills **November 2026**. Each guest with a visit in the month gets an
invoice with `month = 2026-11-01` and 5.00 for each visit. It must be safe to run again: the second run
changes nothing, and after a late visit it updates the amount.

**3. `find_guests.sql`**: rewrite the function with `CREATE OR REPLACE FUNCTION` and the same signature. It
returns the guests whose name **contains** the term, ignoring case, by id. The term is data, never SQL: a
quote, a `%` or a `_` in it is only that character.

Tools: `string_to_table(dish_ids, ',')`, `trim`, `SELECT DISTINCT`, a join with `dishes` that drops unknown ids,
`ON CONFLICT (guest_id, month) DO UPDATE`, `strpos(lower(name), lower(term)) > 0`. In a function that returns a
table, write `g.id` and `g.name`, since `id` alone could mean the output column.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
