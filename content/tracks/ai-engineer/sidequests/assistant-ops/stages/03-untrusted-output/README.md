Your assistant writes SQL for analysts. Treat it like input from a stranger: check it before it
runs, and run it so that even a check you got wrong cannot do harm.

**`check_sql(sql, allowed_tables)`** returns the SQL to run, or raises `UnsafeSQL` with the reason:

| Rule | Reason |
| --- | --- |
| text inside single quotes (with `''` for a quote) is data, never code | `unterminated string` |
| no `--` or `/*` comments | `comments are not allowed` |
| one statement; a trailing `;` is dropped | `one statement only` |
| starts with `SELECT` or `WITH` | `only SELECT is allowed` |
| none of the words in `FORBIDDEN` (`DELETE`, `DROP`, `ATTACH`, `PRAGMA`...) | `DELETE is not allowed` |
| every name after `FROM` or `JOIN` is an allowed table or a CTE of the query | `table users is not allowed` |

Then it adds `LIMIT 100` (`MAX_ROWS`) when there is no limit at the end, and lowers a higher one
to 100.

**`run_readonly(path, sql, timeout)`** opens the SQLite file read-only and returns all rows. A
query still running after `timeout` seconds is stopped with `QueryTimeout` (look at
`set_progress_handler`).

**`html_table(headers, rows)`** renders `<table><tr><th>...</th></tr><tr><td>...</td></tr></table>`
with every header and value escaped.

> [!NOTE]
> The checker is a filter, and filters miss things; the read-only connection and the deadline
> are what make a miss harmless. Use both.
