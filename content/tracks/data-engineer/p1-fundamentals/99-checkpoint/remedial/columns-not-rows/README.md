# Columns, Not Rows

Practice for *A Sales Warehouse from Files*. CSV forgets that `007` is a text, and to add up one column you must read all of them. Formats such as Parquet store each **column** in one piece, make it small, and put a table of contents at the **end**. Build a tiny one. Write `colfile.py`:

**`encode(values) -> dict`** chooses the smallest of three ways to store a column:

- `{"kind": "plain", "values": [...]}`: as it is;
- `{"kind": "runs", "values": [...], "lengths": [...]}`: equal neighbours only once, with their number. `["a", "a", "b"]` → values `["a", "b"]`, lengths `[2, 1]`;
- `{"kind": "dict", "values": [...], "places": [...]}`: each different value once, in the order in which it first appears, and for each row its place in this list.

The smallest is the one with the shortest `json.dumps(…)` of the whole dict. With the same length: plain, then runs, then dict. Values are `str`, `int`, `float`, `bool` or `None`. Careful: in Python `1 == True == 1.0`, but these are three different values here. **`decode(column) -> list`** gives the values back, with the same types.

**`write(file, table)`** writes a `dict` from the column name to its values into a binary file: first the magic `COL1`, then each encoded column as JSON in UTF-8, then the footer as JSON, then the length of the footer as 4 bytes (`big`), and `COL1` again. The footer is `{"rows": n, "columns": {name: [offset, length]}}`; the offsets are from the start of the
file. Columns with different lengths: `ValueError`.

**`read(file, columns=None) -> dict`** reads only the columns that somebody asks for, in this order, or all in the order of the file. It must not read the bytes of other columns: go to the end first, then `seek`. A file without `COL1` at **both** ends: `ValueError`. An unknown column: `KeyError`.

**`row_count(file) -> int`** needs only the footer.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
