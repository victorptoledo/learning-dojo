# Moving Python 3.11 Code to 3.12

Python 3.12 (October 2023) keeps almost all 3.11 code running. What breaks is around the code:
**distutils is gone**, new virtual environments no longer come with setuptools, a few old
modules and aliases were removed, and some old habits now print warnings. This lesson is a plan
in small steps, each easy to undo. It relies on the previous lessons of this folder and on
Testing with pytest (Intermediate).

## Step 1: run the tests on 3.12, still as a 3.11 project

Install 3.12 next to 3.11 and run the suite on it without touching `requires-python`:

```bash
uv python install 3.12
uv run --python 3.12 pytest -W error::DeprecationWarning -W error::SyntaxWarning
```

Turning warnings into errors shows, in one run, what 3.12 removed and what it now warns about.
Keep CI on both versions until the move is done.

## Step 2: fix what was removed

| Removed in 3.12 | What to use |
| --- | --- |
| `distutils` (PEP 632) | `setuptools`, declared in `[build-system] requires`; `sysconfig` for paths |
| setuptools pre-installed in `venv` | `pip install setuptools` or declare it; `pkg_resources` comes with it |
| `asynchat`, `asyncore` (PEP 594) | `asyncio` |
| `smtpd` (PEP 594) | `aiosmtpd` from PyPI |
| `imp` | `importlib` (`importlib.util.find_spec`, `importlib.import_module`) |
| `unittest` aliases such as `assertEquals`, `failUnless`, `assertRegexpMatches` | `assertEqual`, `assertTrue`, `assertRegex` |
| `ssl.wrap_socket()` | `ssl.SSLContext().wrap_socket()` |
| `configparser.SafeConfigParser`, `readfp` | `ConfigParser`, `read_file()` |
| `locale.format()` | `locale.format_string()` |

The setuptools one surprises the most: a build that worked because the venv happened to have
setuptools now fails with `ModuleNotFoundError: No module named 'setuptools'` or `'distutils'`.
The fix is to declare it, not to install it by hand:

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"
```

## Step 3: fix what now warns or behaves differently

- **Invalid escape sequences** give a `SyntaxWarning` (it was a silent `DeprecationWarning`):
  `re.compile("\d+\.\d+")` should be `re.compile(r"\d+\.\d+")`. A future release will make it
  an error.
- **`datetime.utcnow()` and `utcfromtimestamp()`** are deprecated: they return naive values
  that look local. Use `datetime.now(UTC)` and `datetime.fromtimestamp(ts, UTC)`.
- **`@functools.cached_property` no longer locks.** Two threads may now both compute the value
  for one instance. If the getter must run once, guard it with your own lock.

## Step 4: raise the floor

When the suite is green on 3.12 with warnings as errors, raise the floor in one commit:

```toml
[project]
requires-python = ">=3.12"

[tool.ruff]
target-version = "py312"
```

Only now can the code use what 3.12 adds. Let ruff do the rewrite:

```bash
uv run ruff check --select UP040,UP046,UP047 --fix --unsafe-fixes .
```

`UP040` turns `TypeAlias` and `TypeAliasType` into the `type` statement, `UP046` turns
`class Stack(Generic[T])` into `class Stack[T]`, and `UP047` does the same for functions. Read
the diff: a `TypeVar` shared by several classes, or one with a default, needs a look by hand.

## Summary

Test on 3.12 first, with warnings as errors; declare setuptools instead of relying on
`distutils` or the venv; replace the removed modules and aliases; fix escapes and `utcnow()`;
raise `requires-python` and ruff's target last, then let ruff move the syntax.
