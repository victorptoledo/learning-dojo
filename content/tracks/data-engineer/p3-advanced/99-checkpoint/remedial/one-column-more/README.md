# One Column More

Practice for *A Lakehouse Table*. A table lives for years, and its columns change. Nobody writes the ten thousand old files again. Instead, the table has a **schema**, and each file is changed to it while it is read. For that, each column has an **id** that never changes, only its name does. Iceberg does this too. This kata uses `pyarrow` and runs in the `dojo-data` image. Write `evolving.py`.

A `Column` has `id`, `name` and `type` (a `pyarrow` type). `Table(folder, columns)` begins with a list of `(name, type)`, which get the ids 1, 2, 3, …

| Method | What it does |
| --- | --- |
| `append(data: pa.Table)` | writes a new Parquet file. The names and types must be exactly those of the table now, in any order. Otherwise: `ValueError` |
| `add_column(name, type)` | with a **new** id. Old rows have `null` there. A name that exists: `ValueError` |
| `rename_column(old, new)` | the id stays. An unknown name: `KeyError`. A new name that exists: `ValueError` |
| `drop_column(name)` | an unknown name: `KeyError` |
| `widen_column(name, type)` | only `int32` → `int64`, `int32` → `float64` and `float32` → `float64`: nothing can be lost there. Everything else: `ValueError`. An unknown name: `KeyError` |
| `read() -> pa.Table` | all rows, in the order in which they were written, with the names, the types and the order of the columns **now** |

None of the changes touches an old file: the tests compare their bytes.

The trap: drop `email`, and later add a new `email`. The old addresses must **not** come back. With names you cannot see the difference. With ids you can. So write the ids into the files: `pa.field(name, type, metadata={"PARQUET:field_id": "7"})` stores the id, and after `pq.read_schema(path)` it is in `field.metadata[b"PARQUET:field_id"]`.

The files are called `part-00000.parquet`, `part-00001.parquet`, …

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
