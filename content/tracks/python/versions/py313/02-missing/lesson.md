# What Python 3.13 Lacks Next to 3.15

The phases of this track teach Python 3.15. On a 3.13 project, some of that code is a
`SyntaxError` and some uses names that do not exist yet. This lesson lists what 3.14 and 3.15
added, with the 3.13 way to write each. It relies on the previous lesson and on Modern Typing
(Fundamentals).

Keep the project inside 3.13 while you develop on a newer interpreter:
`requires-python = ">=3.13"` in `pyproject.toml`, and ruff with `target-version = "py313"`, which
reports newer syntax. Ruff checks syntax only; run the tests on 3.13 too
(`uv run --python 3.13 pytest`) to catch newer functions.

## Syntax

| Feature | Since | On 3.13 |
| --- | --- | --- |
| Template strings, `t"..."` (PEP 750) | 3.14 | Placeholders and separate values, such as SQL parameters |
| `except A, B:` without brackets (PEP 758) | 3.14 | `except (A, B):` |
| `lazy import json` (PEP 810) | 3.15 | Import inside the function that needs it |
| Unpacking in comprehensions, `[*part for part in parts]` (PEP 798) | 3.15 | `[x for part in parts for x in part]` or `itertools.chain.from_iterable` |

Template strings matter most: they let a library see the literal parts and the values of a
string apart, so `sql(t"... {name}")` can send `name` as a parameter. On 3.13 the caller has to
keep them apart: a query with `?` placeholders and a tuple of values, or a small helper that
builds both from a template, which is this folder's kata.

## Annotations

Since 3.14 annotations are evaluated only when something reads them (PEPs 649 and 749), so a
class can name itself, or a class defined later, without quotes, and `annotationlib` reads them
in several formats. On 3.13, quote forward references or use
`from __future__ import annotations`.

## Library and builtins

| Feature | Since | On 3.13 |
| --- | --- | --- |
| `concurrent.interpreters` (PEP 734) | 3.14 | Processes (`concurrent.futures.ProcessPoolExecutor`) |
| `compression.zstd` (PEP 784) | 3.14 | `zstandard` from PyPI |
| `annotationlib` | 3.14 | `typing.get_type_hints`, or `typing_extensions.get_annotations` |
| `frozendict` (PEP 814) | 3.15 | `types.MappingProxyType` over a private dict |
| `sentinel` (PEP 661) | 3.15 | A unique `object()`, or an `enum` with one member for a better type |
| TypedDict extra items (PEP 728) | 3.15 | `typing_extensions` |

## Runtime

- **UTF-8 by default** (PEP 686, 3.15): on 3.13, `open(path)` uses the locale encoding, which is
  not UTF-8 on many Windows machines. Pass `encoding="utf-8"`, or run with `-X utf8`.
- **Free threading** is experimental in 3.13 and supported from 3.14 (PEP 779). On 3.13, use it
  for experiments only.
- **`return`, `break` or `continue` leaving a `finally` block** gives a `SyntaxWarning` from 3.14
  (PEP 765). It is legal on 3.13, but it already swallows exceptions; avoid it.

## Further reading

- What's New in Python [3.14](https://docs.python.org/3/whatsnew/3.14.html) and
  [3.15](https://docs.python.org/3/whatsnew/3.15.html)
- [PEP 750: Template Strings](https://peps.python.org/pep-0750/)
