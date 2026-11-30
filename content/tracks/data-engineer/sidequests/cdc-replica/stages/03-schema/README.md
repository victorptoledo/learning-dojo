The source team adds a column on a Tuesday. The stream tells you, in order, with a schema event:

```json
{"lsn": 30, "op": "schema", "add": {"phone": "TEXT", "loyalty_points": "INTEGER"}}
```

- Add **`columns() -> list[str]`**: the data columns of `customers`, in table order, without
  `id` and `_lsn`. A new replica has `["name", "email", "city"]`.
- A schema event adds each column that is not there yet (`ALTER TABLE ... ADD COLUMN`), in the
  order given; a column that already exists is left alone, so a redelivered schema event is
  harmless. Columns are part of the database and survive a restart.
- Checking a batch follows the stream: a change may use a column added by a schema event
  **earlier in the same batch** (or before), never one added later. A rejected batch adds no
  column.
- An `after` without a column means `NULL` for it, as before.

| Problem | Text |
|---|---|
| no `add`, or an empty one | `schema change without columns` |
| a name that is not lower-case letters, digits and `_`, starting with a letter | `bad column name 'NAME'` |
| a type other than `TEXT`, `INTEGER` or `REAL` | `bad column type 'TYPE'` |
| a schema event with a `tx` | `schema change inside a transaction` |

> [!TIP]
> Column names go into SQL text, where `?` placeholders cannot reach. Checking them against the
> pattern before use is what keeps a crafted event from running its own SQL.
