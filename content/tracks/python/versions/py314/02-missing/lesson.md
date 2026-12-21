# What Python 3.14 Lacks Next to 3.15

The phases of this track teach Python 3.15, which is only one release ahead of 3.14, so the list
is short. Two of its features are syntax, which ruff catches; the rest are names that do not
exist on 3.14 and fail only when the code runs. This lesson lists them with the 3.14 way to write
each. It relies on the previous lesson and on Lists, Tuples, Dicts, Sets and Comprehensions
(Fundamentals).

Keep the project inside 3.14 while you develop on 3.15: `requires-python = ">=3.14"` and ruff
with `target-version = "py314"`, plus the tests on 3.14 (`uv run --python 3.14 pytest`).

## Syntax

| Feature | On 3.14 |
| --- | --- |
| `lazy import json`, `lazy from pathlib import Path` (PEP 810) | Import inside the function that needs it |
| `[*part for part in parts]` (PEP 798) | `[x for part in parts for x in part]`, `itertools.chain.from_iterable` |
| `{**layer for layer in layers}` (PEP 798) | A loop with `update`, or `functools.reduce(operator.or_, layers, {})` |

Lazy imports matter for start-up time: a command-line tool that imports pandas at the top pays
for it even for `--help`. On 3.14, the import moves into the function that uses pandas, and a
type checker still needs it at the top under `if TYPE_CHECKING:`.

## Builtins and library

| Feature | On 3.14 |
| --- | --- |
| `frozendict` (PEP 814), immutable and hashable | `types.MappingProxyType` over a private copy (read-only, not hashable), or a small `Mapping` class with `__hash__` |
| `sentinel("MISSING")` (PEP 661) | `MISSING = object()`; an `enum` with one member gives a precise type |
| TypedDict extra items (PEP 728) | `typing_extensions` |
| `profiling.sampling` (Tachyon) and `profiling.tracing` (PEP 799) | `cProfile`, or a sampling profiler from PyPI such as py-spy |

```python
from types import MappingProxyType

DEFAULTS = MappingProxyType({"timeout": 30, "retries": 3})
DEFAULTS["timeout"] = 5   # TypeError: 'mappingproxy' object does not support item assignment
```

## Runtime

**UTF-8 by default** (PEP 686): on 3.14, `open(path)` without an encoding uses the locale, which
is not UTF-8 on many Windows machines. Pass `encoding="utf-8"` everywhere; it keeps working on
3.15.

## Further reading

- [What's new in Python 3.15](https://docs.python.org/3/whatsnew/3.15.html)
- [types.MappingProxyType](https://docs.python.org/3/library/types.html#types.MappingProxyType)
