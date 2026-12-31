# Sorted Before Saved

Practice for *A Partitioned Parquet Lake*. Folders for days help only when you ask for a day. For a search by customer you would need a million folders. Table formats have another idea: keep a small **manifest** with the smallest and the largest value in each file, and **sort** the rows before you write. Then the values of one customer are in one or two
files. This kata uses `pyarrow` and runs in the `dojo-data` image. Write `clustered.py`.

**`write_files(table, folder, sort_by, rows_per_file) -> Manifest`**

- sorts the table by this column (rows with the same value keep their order), and writes `part-00000.parquet`, `part-00001.parquet`, … with at most `rows_per_file` rows each. A table without rows has no file;
- returns a `Manifest` with one `FileInfo(name, rows, low, high)` for each file and column: `manifest.files[i].stats["customer"]` is `(low, high)`. A column with only `null` in this file has `None`.

Do **not** write a sorted table when `sort_by` is `None`: keep the order as it is.

**`files_for(manifest, column, low, high) -> list[str]`**: the files that can have a value from `low` to `high`, both included. A file with `None` as its range has none.

**`read_range(folder, manifest, column, low, high, columns=None) -> pa.Table`** reads only these files, and returns exactly the rows in the range, with the asked columns (all when `None`). The column of the filter need not be one of them. Nothing found: a table with the right columns and no rows. When the manifest has no file at all: `ValueError`.

**`overlap(manifest, column) -> float`** shows how good the sorting is: how many files a search for **one** value must read on average. For every file take its `low` and count the files whose range has this value. Return the average of these counts. `1.0` is perfect. Files without a range do not count at all, and without any file it is `0.0`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
