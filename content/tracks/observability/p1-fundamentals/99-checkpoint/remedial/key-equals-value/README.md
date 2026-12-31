# Key Equals Value

Practice for *Telemetry for the Shop*. A log for machines can be easy to read for people too. The format *logfmt* is only names and values in one line:

```text
level=error msg="could not pay" user=7 ms=1500 retry
```

Write `logfmt.py`.

**`write(fields) -> str`** makes a line from a dictionary, in its order.

- A key has letters, digits, `_`, `.` and `-`. Everything else is a `ValueError`.
- `True`, `False` and `None` become `true`, `false` and `null`. All other values are written with `str`.
- A value needs quotes when it is empty or has a space, a `"`, a `=`, a `\`, or a line break, a `\r` or a tab in it. Inside of quotes: `\"`, `\\`, `\n`, `\r` and `\t`. So one event is always **one line**, also when a stranger writes a line break into a name.

**`parse(line) -> dict[str, str]`** is the way back. All values are texts. A value without quotes ends at the next space, and it can have a `=` in it. A key without `=` has the value `true`, `a=` is empty, and the same key twice: the last one counts. Everything else is a `ValueError`: a quote that is not closed, a quote in the middle of a value, something directly after
a quote, a bad key.

**`find(lines, query) -> list[dict[str, str]]`** returns the events that fit **all** conditions of the query, separated by spaces:

| Condition | Fits when |
| --- | --- |
| `level=error`, `level!=error` | the text is the same, or not. A missing field fits only `!=` |
| `ms>500`, `>=`, `<`, `<=` | both are numbers, and it is so |
| `msg~timeout` | the text is in it, without case |

A value in a query can have quotes: `msg~"not pay"`. Lines that are no logfmt are skipped, and empty ones too. An empty query fits everything. A bad condition: `ValueError`.

**`count_by(lines, query, key) -> dict[str, int]`** counts the found events by one field, the most frequent first, then by the value. Events without this field are left out.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
