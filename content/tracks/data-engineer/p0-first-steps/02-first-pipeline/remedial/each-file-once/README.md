# Each File Once

Practice for *Your First Pipeline*. A partner puts CSV files into a folder: `sales-2031-05-01.csv`, `sales-2031-05-02.csv`, … Your job runs every night. It must load the new ones, and never load a file twice. Write `inbox.py`. The database is SQLite, from the standard library.

**`load_new(conn, folder) -> Report`** goes through all `*.csv` files in the folder, sorted by name. The columns are `day,shop,cents`.

- It creates the tables when they are not there: `sales(file, day, shop, cents)` and `files(name, checksum, rows)`.
- A file that is in `files` with the same checksum (SHA-256 of its bytes) is skipped.
- The same name with **another** checksum: the partner has corrected the file. Delete the old rows of this file and load the new ones.
- Another name with a checksum that is there already: somebody has copied a file. Skip it, and do not write it into `files`. This is also true for two equal files in the same run.
- Each file is loaded **completely or not at all**. A file with a mistake (a missing column, or `cents` that is no whole number) changes nothing: not its old rows, not `files`. The next files are loaded anyway.

`Report` has four lists of file names: `loaded`, `corrected`, `skipped` and `failed`.

**`total(conn) -> int`** returns the sum of all `cents`, 0 without any.

A crash can come between any two steps, so the rows and the line in `files` belong into **one transaction**. `with conn:` does that.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
