# Safe Queries Without Template Strings

This service supports **Python 3.13**: `pyproject.toml` says `requires-python = ">=3.13"`, and the
dojo runs ruff with target-version `py313`, so template strings (`t"..."`, Python 3.14) fail the
check. Write `build_query(template, /, **values)` in `query.py`. It returns the SQL text for
`sqlite3` and a tuple of parameters, and **no value ever becomes part of the SQL text**:

```python
build_query("SELECT * FROM users WHERE name = {name} AND age > {age}", name="Ana", age=30)
# ("SELECT * FROM users WHERE name = ? AND age > ?", ("Ana", 30))
```

1. Each `{name}` field becomes `?`, and its value is added to the parameters, in order. The same
   name may appear twice.
2. A value that is a `list` or `tuple` becomes one `?` per item, separated by `", "`, for `IN`:
   `{ids}` with `ids=[1, 2, 3]` gives `?, ?, ?`. An empty list raises `ValueError`.
3. `{name:ident}` is an identifier (a table or column name), which cannot be a parameter. It must
   match `[A-Za-z_][A-Za-z0-9_]*`, or `ValueError`; it goes in the text in double quotes:
   `{table:ident}` with `table="users"` gives `"users"`.
4. `{{` and `}}` stay literal braces. A missing value raises `KeyError`.
5. Anything else raises `ValueError`: positional or empty fields (`{}`, `{0}`), attributes and
   indexes (`{user.name}`, `{ids[0]}`), conversions (`{name!r}`) and other format specs.

Use `string.Formatter().parse(template)` to split the template; do not use regular expressions on
the template itself, nor `str.format`, `%` or f-strings to put values into it.
