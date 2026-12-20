# What Python 3.15 Added over 3.14

Python 3.15 (October 2026) is the release the phases of this track teach, with bug fixes until
October 2028 and security fixes until October 2031. This lesson collects what is new in it, so
you can tell 3.15 code from older code and know which features the phases rely on. It relies on
the Fundamentals phase.

## Lazy imports (PEP 810)

```python
lazy import pandas
lazy from requests import Session

def report(path):
    return pandas.read_csv(path)   # pandas is imported here, the first time
```

A lazy import binds the name at once but loads the module the first time the name is used, so a
command-line tool no longer pays for every import when it only prints `--help`. An import error
shows up at first use, with a traceback that names both places. `lazy` is allowed only at module
level, not inside functions, classes or `try` blocks, and not with `import *`.
`-X lazy_imports=all` (or `PYTHON_LAZY_IMPORTS=all`) makes eligible module-level imports lazy
without changing the code.

## New builtins: frozendict and sentinel

```python
DEFAULTS = frozendict(timeout=30, retries=3)    # PEP 814
DEFAULTS["timeout"] = 5   # TypeError
{DEFAULTS: "cached"}      # hashable when its values are

MISSING = sentinel("MISSING")                   # PEP 661

def get(key, default=MISSING):
    if default is MISSING: ...
```

A `frozendict` is not a subclass of `dict`; it compares without regard to order. Check for it
with `collections.abc.Mapping`, or `isinstance(value, (dict, frozendict))`. A sentinel prints its
name, survives `copy` and pickling, and can appear in a type, such as `int | MISSING`.

## Unpacking in comprehensions (PEP 798)

```python
[*row for row in rows]          # flatten, like [x for row in rows for x in row]
{*tags for tags in posts}       # union of sets
{**layer for layer in layers}   # merge dicts, later ones win
```

## UTF-8 by default (PEP 686)

`open(path)` without an encoding uses UTF-8 on every platform, whatever the locale.
`encoding="locale"` asks for the old behaviour, and `PYTHONUTF8=0` restores it for the process.

## Profiling (PEP 799)

The new `profiling` package groups the profilers: `profiling.tracing` is the deterministic
profiler (`cProfile` stays as an alias), and `profiling.sampling`, called Tachyon, samples the
stacks of a running process with almost no overhead:

```bash
python -m profiling.sampling run script.py
python -m profiling.sampling attach 1234
```

## Typing

| PEP | Feature |
| --- | --- |
| 728 | `TypedDict` with `closed=True` or `extra_items=...` |
| 747 | `TypeForm[T]` for values that are themselves types |
| 800 | Disjoint bases in the type system |

## Interpreter and platform

- `.start` files (PEP 829) name a `pkg.mod:callable` to run at start-up, replacing the hidden
  `import` lines of `.pth` files.
- The experimental JIT is faster (7% to 8% on the standard benchmarks on x86-64 Linux), and
  error messages suggest more fixes.
- Free-threaded builds get a stable ABI (PEP 803), frame pointers are on by default (PEP 831),
  and `math.integer` groups the integer functions (PEP 791).

## Further reading

- [What's new in Python 3.15](https://docs.python.org/3/whatsnew/3.15.html)
- [PEP 810: Explicit lazy imports](https://peps.python.org/pep-0810/)
- [PEP 814: Add frozendict built-in type](https://peps.python.org/pep-0814/)
