# What Python 3.11 Added over 3.10

Python 3.11 (October 2022) is the oldest release in this track's version list, and still
receives security fixes until October 2027. Much production code runs on it. The phases teach
Python 3.15; this lesson lists what 3.11 added over 3.10, so you know what you can count on in a
3.11 codebase. It relies on the Fundamentals phase.

## Faster CPython

Python 3.11 is between 10% and 60% faster than 3.10, about 1.25 times on average on the standard
benchmark suite, with no change to your code. The interpreter specialises bytecode for the types
it sees, and function calls got cheaper.

## Exception groups and except* (PEP 654)

Several errors can now travel together in an `ExceptionGroup`, and `except*` handles the ones of
each type:

```python
try:
    async with asyncio.TaskGroup() as group:
        group.create_task(fetch_users())
        group.create_task(fetch_orders())
except* TimeoutError as timeouts:
    log(f"{len(timeouts.exceptions)} calls timed out")
except* ValueError as bad:
    log(f"bad data: {bad.exceptions}")
```

`asyncio.TaskGroup`, also new in 3.11, cancels the other tasks when one fails and raises every
error together, where `asyncio.gather` returned only the first one.

## Notes on exceptions (PEP 678)

```python
try:
    load(path)
except ValueError as error:
    error.add_note(f"while reading {path}")
    raise
```

The note is printed under the traceback.

## tomllib (PEP 680)

```python
import tomllib

with open("pyproject.toml", "rb") as file:   # binary mode
    config = tomllib.load(file)
```

It only reads TOML; writing still needs a third-party package.

## Error locations (PEP 657)

Tracebacks point at the exact expression that failed, with `^^^^` under it, so
`data["user"]["name"]` shows which subscript raised.

## Typing

| PEP | Feature |
| --- | --- |
| 673 | `typing.Self` for methods that return their own class |
| 655 | `Required` and `NotRequired` for single `TypedDict` keys |
| 646 | Variadic generics, `TypeVarTuple` |
| 675 | `LiteralString` for APIs that must get a literal (such as SQL) |
| 681 | `dataclass_transform` for libraries that build dataclass-like classes |

## Smaller additions

`enum.StrEnum`, `datetime.UTC` (an alias of `timezone.utc`), `contextlib.chdir`, and the `-P`
option (or `PYTHONSAFEPATH`) that stops Python from putting the script's folder on `sys.path`.

## Deprecated

PEP 594 deprecated many old standard-library modules (`cgi`, `telnetlib`, `nntplib` and others),
which Python 3.13 removed.

## Further reading

- [What's New In Python 3.11](https://docs.python.org/3/whatsnew/3.11.html)
- [PEP 654: Exception Groups and except*](https://peps.python.org/pep-0654/)
- [tomllib](https://docs.python.org/3/library/tomllib.html)
