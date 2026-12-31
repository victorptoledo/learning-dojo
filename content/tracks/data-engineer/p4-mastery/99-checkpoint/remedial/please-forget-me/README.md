# Please Forget Me

Practice for the *Final Exam*. A letter arrives: "Delete all my data." You have 30 days. The customer table is easy. But there are orders, and the addresses of the orders, and a law says that invoices stay for ten years. Write a plan that a person can check **before** it runs. In `forget.py`:

A `Table` has a `name`, its `key` column, `links` (a dictionary from a column to the table that it points to), `on_forget` and `personal` (the set of columns with personal data). `on_forget` is:

- `"delete"`: the row goes away;
- `"mask"`: the row stays, and its personal columns become `None`;
- `"keep"`: by law. The row stays as it is, and so do all rows that it links to, directly or further on: they may only be **masked** at most. An invoice must not point to nothing.

`data` is a dictionary from the name of the table to its rows (dictionaries).

**`plan(tables, data, table, key) -> list[Step]`** finds everything about the person: begin with this row, then all rows that link to it, then all rows that link to those, and so on. Go only in **this** direction: an order links to a product, but the product is not about the person. For each found row:

- `Step(action, table, key)` with the action `delete`, `mask` or `keep`;
- a row that should be deleted, but a row **that is not deleted** links to it, is masked. This is so for every row that stays, kept or masked, so it can go on from row to row;
- masking a table without personal columns changes nothing: the action is `keep`.

The order: first all `delete` steps, so that a row is deleted **before** the rows that it links to; then `mask`, then `keep`. Where the order is free, sort by table and then by key. The links have no circles between the tables, except that a table can link to itself (an answer to a comment): then the answers go first.

**`apply(tables, data, steps) -> dict`** returns the new data. The old one stays as it is.

An unknown table or key: `KeyError`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
