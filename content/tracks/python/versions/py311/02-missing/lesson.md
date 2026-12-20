# What Python 3.11 Lacks Next to 3.15

The phases of this track teach Python 3.15. On a 3.11 project some of that code is a
`SyntaxError`, and some uses functions that do not exist yet. This lesson lists what 3.12 to 3.15
added, with the 3.11 way to write each. It relies on the previous lesson and on Modern Typing
(Fundamentals).

Two settings keep a project inside 3.11 while you develop on a newer interpreter:
`requires-python = ">=3.11"` in `pyproject.toml`, and ruff with `target-version = "py311"`, which
reports syntax newer than 3.11 ("Cannot use type parameter lists on Python 3.11"). Ruff checks
syntax only; run the tests on 3.11 too (`uv run --python 3.11 pytest`) to catch newer functions.

## Syntax

| Feature | Since | On 3.11 |
| --- | --- | --- |
| Type parameter lists, `def first[T](items: list[T]) -> T` (PEP 695) | 3.12 | `T = TypeVar("T")`, `class Stack(Generic[T])` |
| The `type` statement, `type UserId = int` (PEP 695) | 3.12 | `UserId: TypeAlias = int` |
| Same quotes, backslashes and comments inside f-string expressions (PEP 701) | 3.12 | Other quotes: `f"{', '.join(names)}"` |
| Template strings, `t"..."` (PEP 750) | 3.14 | Pass values separately, such as SQL parameters |
| `except A, B:` without brackets (PEP 758) | 3.14 | `except (A, B):` |
| `lazy import json` (PEP 810) | 3.15 | Import inside the function that needs it |
| Unpacking in comprehensions, `[*part for part in parts]` (PEP 798) | 3.15 | `[x for part in parts for x in part]` or `itertools.chain` |

```python
# 3.12+
class Stack[T]:
    def push(self, item: T) -> None: ...

# 3.11
from typing import Generic, TypeVar

T = TypeVar("T")

class Stack(Generic[T]):
    def push(self, item: T) -> None: ...
```

## Annotations

Since 3.14 annotations are evaluated only when something reads them (PEPs 649 and 749), so a
class can name itself, or a class defined later, without quotes. On 3.11, write the forward
reference as a string (`def merge(self, other: "Node") -> "Node"`) or start the module with
`from __future__ import annotations`.

## Library and builtins

| Feature | Since | On 3.11 |
| --- | --- | --- |
| `itertools.batched` | 3.12 | A loop over `islice` |
| `typing.override` (PEP 698) | 3.12 | `typing_extensions.override` |
| `copy.replace` | 3.13 | `dataclasses.replace`, or `_replace` on named tuples |
| `warnings.deprecated` (PEP 702) | 3.13 | A decorator that calls `warnings.warn(..., DeprecationWarning)` |
| `typing.TypeIs` (PEP 742), type parameter defaults (PEP 696) | 3.13 | `typing_extensions` |
| `annotationlib`, `concurrent.interpreters`, `compression.zstd` | 3.14 | Not available |
| `frozendict` (PEP 814), `sentinel` (PEP 661) | 3.15 | `types.MappingProxyType` over a private dict; a unique `object()` |

## Runtime

- **UTF-8 by default** (PEP 686, 3.15): on 3.11, `open(path)` uses the locale encoding, which is
  not UTF-8 on many Windows machines. Always pass `encoding="utf-8"`.
- **Free-threaded builds** (no GIL) are experimental in 3.13 and supported from 3.14; 3.11 always
  has the GIL, so CPU-bound parallel work needs processes.
- **The new interactive shell** with multiline editing and colour came in 3.13.

## Further reading

- What's New in Python [3.12](https://docs.python.org/3/whatsnew/3.12.html),
  [3.13](https://docs.python.org/3/whatsnew/3.13.html),
  [3.14](https://docs.python.org/3/whatsnew/3.14.html) and
  [3.15](https://docs.python.org/3/whatsnew/3.15.html)
- [Ruff: target-version](https://docs.astral.sh/ruff/settings/#target-version)
