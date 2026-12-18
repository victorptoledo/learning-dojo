# Document Flattener

A MongoDB collection has landed as raw JSON. Write `flatten(docs, name)` in `flatten.py`, which
turns it into relational tables the way ingestion tools do, and reports where documents disagree
on types. Standard library only. `Table` is given:

```python
@dataclass
class Table:
    name: str
    columns: list[tuple[str, str]]   # (column, type)
    rows: list[tuple]                # one tuple per row, in column order
    widened: list[str]               # columns that had more than one type, sorted
```

`flatten` returns a `dict` from table name to `Table`, with tables in the order they first
appear while reading the documents in order (the root table always first).

## Shapes

- **Root table** `name`: one row per document, in order. Every document must have `_id`
  (otherwise `ValueError`); it is the key column.
- **Nested objects** become columns named by their path: `customer.address.city`. An empty
  object adds nothing.
- **Arrays** become a **child table** named `<table>__<path>` (`orders__items`, and for an array
  inside an item, `orders__items__options`). Each element is a row with `_parent_id` (the key of
  the row it came from) and `_index` (its position), then:
  - an object element is flattened by the same rules;
  - any other element goes in a column `value`.
  A child row's key, used as `_parent_id` by its own children, is `"<_parent_id>.<_index>"`
  (`"o2.0"`).
  A child table exists only once an element has been seen (empty arrays create nothing).
- A field missing from a document is `None` in that row.

## Columns and types

Key columns first (`_id`, or `_parent_id` then `_index`), then the other columns sorted by name.
A value's type is `null`, `bool`, `int`, `float` or `string`. A column's type ignores `null`s:

| Non-null types seen | Column type | Values |
| --- | --- | --- |
| none | `null` | all `None` |
| one type | that type | as they are |
| `int` and `float` | `float` | ints become floats (`30` → `30.0`) |
| anything else (bool with int, a number with a string, ...) | `string` | non-strings written with `json.dumps` (`True` → `"true"`, `1` → `"1"`) |

`None` stays `None` in every column. A column with more than one non-null type is listed in
`widened`.

There are 2 tests in `tests/test_visible.py` and 9 hidden ones.
