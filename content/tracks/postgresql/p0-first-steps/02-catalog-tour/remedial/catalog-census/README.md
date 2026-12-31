# Catalog Census

Practice for *Catalog Tour*. `fixture/01_school.sql` creates the schema `school` with four tables. Answer
from the **system catalogs**, never from the rows:

| File | Columns | Rows and order |
| --- | --- | --- |
| `no_primary_key.sql` | `table_name` | the ordinary tables (`relkind = 'r'`) of the schema `school` that have no primary key, by name |
| `column_count.sql` | `table_name`, `columns` | each ordinary table of `school` with its number of columns; not the system columns, not the dropped ones. Most columns first, then name |
| `big_indexes.sql` | `index_name`, `table_name`, `bytes` | the indexes of `school` larger than 100 kB (`102400` bytes), largest first |

Where things are:

- `pg_class` has one row for each table **and** each index; `relnamespace` points to `pg_namespace`, whose
  `nspname` is the schema's name.
- `pg_constraint` has `conrelid` (the table) and `contype` (`'p'` for a primary key).
- `pg_attribute` has `attrelid`, `attnum` (negative for system columns) and `attisdropped`.
- `pg_index` joins `indexrelid` (the index) to `indrelid` (its table). `pg_relation_size(oid)` gives bytes.

Join on the oid, not on the name: another schema can have a table with the same name, and a hidden test
creates one. Try it with `docker run -it --rm --network none -v "${PWD}:/work" dojo-sql play`; `\d school.*`
shows what you should find.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
