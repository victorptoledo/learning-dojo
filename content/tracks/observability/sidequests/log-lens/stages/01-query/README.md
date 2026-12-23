`parse_line(line)` returns the record in a line, or `None` when the line is not JSON or not a JSON object.

`compile_query(query)` returns a **function** from a record to `True` or `False`. A query is a list of terms separated by
spaces, and a record must match **all** of them. An empty query matches everything.

| Term | Matches |
| --- | --- |
| `route=/pay` | the field, written as text, is exactly that |
| `route!=/pay` | it is not, or the field is missing |
| `error~timeout` | the field contains that text, in upper or lower case |
| `ms>250` (also `>=`, `<`, `<=`) | the field is a number, and the comparison holds |
| `level>=warn` | levels compare by severity: `debug`, `info`, `warn`, `error`, `fatal`, in any case |
| `declined` | `msg` contains that word, in upper or lower case |
| `-route=/health` | a minus in front of any term reverses it |

- A value with spaces goes in double quotes: `error~"card declined"`, or `"card declined"` alone.
- `http.status` is the field `status` inside the object `http`, or a field with that whole name, which wins.
- Values that are not text are compared as JSON writes them: `cached=true`, `http.status=500`.
- A missing field, or `null`, matches none of `=`, `~` and the comparisons. A field that is text does not match a numeric
  comparison, and `true` is not a number.
- Raise `QueryError` for a quote that is never closed and for a comparison with something that is no number, such as
  `ms>fast`. Raise it **when compiling**, before any record is read.

> [!TIP]
> Turn each term into a small function first. The query is then `all(...)` over a list.
