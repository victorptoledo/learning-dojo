# Moving Python 3.13 Code to 3.14

Python 3.14 (October 2025) changes a few defaults that older code relied on without saying so:
how `multiprocessing` starts workers on Linux, whether `asyncio.get_event_loop()` creates a
loop, and when annotations are evaluated. This lesson is a plan in small steps, each easy to
undo. It relies on the previous lessons of this folder and on Testing with pytest (Intermediate).

## Step 1: run the tests on 3.14, still as a 3.13 project

```bash
uv python install 3.14
uv run --python 3.14 pytest -W error::DeprecationWarning -W error::SyntaxWarning
```

## Step 2: check the changed defaults

- **`forkserver` is the default start method** for `multiprocessing` and `ProcessPoolExecutor`
  on Unix other than macOS (Windows and macOS already used `spawn`). Workers no longer inherit
  a copy of the parent's memory, so module-level state filled at run time is empty in them, and
  what you send must pickle. Pass the data explicitly, use `initializer=`, or ask for
  `mp_context=multiprocessing.get_context("fork")` on purpose.
- **`asyncio.get_event_loop()`** raises `RuntimeError` when there is no current event loop,
  instead of creating one. Use `asyncio.run(main())`, or `asyncio.Runner` to run several coroutines with
  blocking code between them.
- **`functools.partial` is a method descriptor**: stored on a class, it is now bound like a
  function. Wrap it in `staticmethod()` to keep 3.13's behaviour (3.13 warned about it).
- **`pickle.dumps`** raises `PicklingError` for failures that used to raise `AttributeError`,
  `ImportError` and others; catch `PicklingError` too.
- **`return`, `break` or `continue` that leave a `finally`** give a `SyntaxWarning` (PEP 765).
  They also swallow exceptions, so remove them.

## Step 3: replace what was removed

| Removed in 3.14 | What to use |
| --- | --- |
| `ast.Num`, `ast.Str`, `ast.Bytes`, `ast.NameConstant`, `ast.Ellipsis`; `Constant.n`, `.s` | `ast.Constant` and `.value`; `visit_Constant` |
| asyncio child watchers | Nothing: the event loop handles child processes |
| `pkgutil.find_loader()`, `get_loader()` | `importlib.util.find_spec()` |
| `urllib.request.URLopener`, `FancyURLopener` | `urlopen()`, `build_opener()` |
| `sqlite3.version`; a sequence of parameters with named placeholders | `sqlite3.sqlite_version`; a dict for `:name` placeholders |
| Copying or pickling `itertools` iterators | Materialise the values first |

## Step 4: annotations

Annotations are now evaluated lazily (PEPs 649 and 749). Annotated code keeps working, and
most programs need no change. Code that **reads** `__annotations__` should move to
`annotationlib.get_annotations()`, and libraries that build classes from annotations (Pydantic,
SQLAlchemy, attrs, dataclass-like frameworks) need a release that supports 3.14. Remove the
quotes around forward references and `from __future__ import annotations` only after raising
the floor.

## Step 5: raise the floor

```toml
[project]
requires-python = ">=3.14"

[tool.ruff]
target-version = "py314"
```

Now template strings (`t"..."`), `except A, B:` without brackets, `compression.zstd` and
`concurrent.interpreters` are available, and the free-threaded build is supported.

## Summary

Test on 3.14 first; check worker state under `forkserver`, `get_event_loop()` at import and
`partial` on classes; replace the removed `ast` classes and other APIs; update the libraries
that read annotations; raise `requires-python` and ruff's target last.
