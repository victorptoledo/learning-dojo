# What Python 3.12 Lacks Next to 3.15

The phases of this track teach Python 3.15. On a 3.12 project, some of that code is a
`SyntaxError` and some uses names that do not exist yet. This lesson lists what 3.13 to 3.15
added, with the 3.12 way to write each. It relies on the previous lesson and on Modern Typing
(Fundamentals).

Keep the project inside 3.12 while you develop on a newer interpreter:
`requires-python = ">=3.12"` in `pyproject.toml`, and ruff with `target-version = "py312"`, which
reports newer syntax. Ruff checks syntax only; run the tests on 3.12 too
(`uv run --python 3.12 pytest`) to catch newer functions.

## Syntax

| Feature | Since | On 3.12 |
| --- | --- | --- |
| Template strings, `t"..."` (PEP 750) | 3.14 | Pass values separately, such as SQL parameters |
| `except A, B:` without brackets (PEP 758) | 3.14 | `except (A, B):` |
| `lazy import json` (PEP 810) | 3.15 | Import inside the function that needs it |
| Unpacking in comprehensions, `[*part for part in parts]` (PEP 798) | 3.15 | `[x for part in parts for x in part]` or `itertools.chain.from_iterable` |

## Annotations

Since 3.14, annotations are evaluated only when something reads them (PEPs 649 and 749), so a
class can name itself, or a class defined later, without quotes. On 3.12, quote the forward
reference (`def merge(self, other: "Node") -> "Node"`) or start the module with
`from __future__ import annotations`. Aliases made with the `type` statement are already lazy on
3.12, so `type Tree = dict[str, Tree]` works.

## Library and builtins

| Feature | Since | On 3.12 |
| --- | --- | --- |
| `warnings.deprecated` (PEP 702) | 3.13 | A decorator that calls `warnings.warn(..., DeprecationWarning, stacklevel=2)`, or `typing_extensions.deprecated` |
| `typing.TypeIs` (PEP 742), `typing.ReadOnly` (PEP 705) | 3.13 | `typing_extensions` |
| Type parameter defaults, `class Box[T = int]` (PEP 696) | 3.13 | `typing_extensions.TypeVar("T", default=int)` |
| `copy.replace` | 3.13 | `dataclasses.replace`, or `_replace` on named tuples |
| `annotationlib`, `concurrent.interpreters`, `compression.zstd` | 3.14 | Not available |
| `frozendict` (PEP 814), `sentinel` (PEP 661) | 3.15 | `types.MappingProxyType` over a private dict; a unique `object()` |
| TypedDict extra items (PEP 728) | 3.15 | `typing_extensions` |

Default type parameters are syntax: `class Box[T = int]` is a `SyntaxError` on 3.12, and ruff
reports it.

## Runtime

- **UTF-8 by default** (PEP 686, 3.15): on 3.12, `open(path)` uses the locale encoding, which is
  not UTF-8 on many Windows machines. Pass `encoding="utf-8"`.
- **Free-threaded builds** (no GIL) are experimental in 3.13 and supported from 3.14; 3.12
  always has the GIL, so CPU-bound parallel work needs processes.
- **The new interactive shell** with multiline editing and colour came in 3.13.
- **`locals()`** in a function returns a new snapshot on each call from 3.13 (PEP 667). Code that
  read what `exec()` assigned through a dict returned by an earlier `locals()` call must pass its
  own namespace dict to `exec()`.

## Further reading

- What's New in Python [3.13](https://docs.python.org/3/whatsnew/3.13.html),
  [3.14](https://docs.python.org/3/whatsnew/3.14.html) and
  [3.15](https://docs.python.org/3/whatsnew/3.15.html)
- [typing_extensions](https://typing-extensions.readthedocs.io/)
