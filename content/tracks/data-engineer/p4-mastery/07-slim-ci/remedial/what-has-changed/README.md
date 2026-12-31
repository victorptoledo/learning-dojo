# What Has Changed?

Practice for *Slim CI*. Your pull request makes a query faster. Is the result still the same? A good review of data work shows the **difference between the two tables**: the one from production and the one from your branch. Write `datadiff.py`. Tables are lists of dictionaries.

**`diff(before, after, key, tolerance=0.0) -> Diff`** compares the rows with the same key. `key` is a list of columns.

- `added` and `removed`: the keys that are only in one of them, as tuples, sorted.
- `changed`: a dictionary from the column to the sorted keys where its value is different. Only columns with a difference are in it, in the order of the rows' columns in `before`.
- `new_columns` and `lost_columns`: sorted. They are not in `changed`. The columns are those of the first row. An empty table has no columns, and then both lists are empty.
- `same`: how many rows are the same in all common columns.
- Two numbers (`int` or `float`, but not `bool`) are the same when they are at most `tolerance` apart. `None` is the same only as `None`. Everything else must be equal **and** of the same type: `5` and `"5"` are a famous mistake.
- A key that is there twice in one of the tables: `ValueError`. Then you cannot compare anything.

**`report(result) -> str`** for the pull request:

```text
2 rows added, 1 row removed, 3 rows changed, 994 rows the same
column added: city
column lost: zip
cents: 3 rows, for example 17, 18
```

- `row` for exactly 1, otherwise `rows`. "Changed" counts rows, not cells.
- The two lines about columns have the names with `, ` between, and are only there when they have something to say.
- One line for each changed column, with the first **three** keys. A key with several parts is `2031-05-01/7`.
- No difference at all: only the text `no differences`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
