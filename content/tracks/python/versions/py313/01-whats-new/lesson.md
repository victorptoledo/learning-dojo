# What Python 3.13 Added over 3.12

Python 3.13 (October 2024) is the first release with the longer support policy: two years of
bug fixes, then three of security fixes, until October 2029. The phases teach Python 3.15; this
lesson lists what 3.13 added over 3.12, so you know what you can count on in a 3.13 codebase. It
relies on the Fundamentals phase.

## A new interactive shell

`python` with no arguments now opens a shell based on PyPy's: multiline editing with history,
`exit` and `help` without brackets, colour, F1 for help, F2 for history without prompts, and
F3 for a paste mode. Tracebacks are coloured too (`PYTHON_COLORS=0` or `NO_COLOR` turn it off).

Error messages got sharper. A script named `random.py` that shadows the standard module now
says so: `consider renaming '/home/me/random.py' since it has the same name as the standard
library module named 'random'`.

## Free threading and a JIT, both experimental

- **PEP 703**: a separate build, `python3.13t`, runs without the global interpreter lock, so
  threads can run Python code on several cores at once. It is experimental in 3.13, slower for
  single-threaded code, and C extensions must declare support.
- **PEP 744**: a basic just-in-time compiler, off by default, built only on request.

Neither changes the default interpreter. The lesson asyncio, Threads, Processes, the GIL and
Free-Threading (Advanced) explains why the GIL matters.

## Typing

| PEP | Feature |
| --- | --- |
| 702 | `@warnings.deprecated("use new_api")`: a runtime warning that type checkers also report |
| 742 | `TypeIs[T]`: narrows in both branches, where `TypeGuard` narrowed only the `True` one |
| 696 | Defaults for type parameters: `class Box[T = int]` |
| 705 | `ReadOnly[...]` for `TypedDict` items |

```python
from typing import TypeIs
from warnings import deprecated

def is_str(value: object) -> TypeIs[str]:
    return isinstance(value, str)

@deprecated("use load_config")
def read_config(path: str) -> dict: ...
```

## Library

- `copy.replace(obj, **changes)`: a modified copy of a dataclass, a named tuple, a `datetime` or
  any class with `__replace__`.
- `dbm.sqlite3` is the default `dbm` backend; `random` has a command line
  (`python -m random`); `base64.z85encode`; `argparse` can mark options deprecated.
- `PEP 667`: `locals()` in a function returns a snapshot with defined semantics, and debuggers
  can change local variables reliably.
- Docstrings lose their common leading indentation at compile time.

## Platforms and removals

iOS and Android are supported at tier 3 (PEPs 730 and 738). PEP 594 removed 19 old modules
(`cgi`, `telnetlib`, `imghdr` and others), and `lib2to3` is gone; the upgrade lesson of the
Python 3.12 folder covers each.

## Further reading

- [What's New In Python 3.13](https://docs.python.org/3/whatsnew/3.13.html)
- [Free-threaded CPython](https://docs.python.org/3/howto/free-threading-python.html)
- [PEP 742: Narrowing types with TypeIs](https://peps.python.org/pep-0742/)
