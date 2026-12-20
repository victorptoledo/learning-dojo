# Deprecations Without warnings.deprecated

This library supports **Python 3.12**: `pyproject.toml` says `requires-python = ">=3.12"`, and the
dojo runs ruff with target-version `py312`. `warnings.deprecated` is Python 3.13, so it is not
allowed here: write your own in `deprecation.py`.

`deprecated(message, *, category=DeprecationWarning)` returns a decorator, like the 3.13 one:

1. On a **function**, each call emits `warnings.warn(message, category)` and then runs the
   function with the same arguments, returning its result. The warning must point at the line
   that called the old function (its `filename` is the caller's file), not at your wrapper.
2. The wrapper keeps the function's `__name__`, `__qualname__`, `__doc__` and `__wrapped__`, and
   sets `__deprecated__` to the message.
3. On a **class**, creating an instance emits the warning; the decorator returns the same class,
   so `isinstance` and subclassing keep working, and sets `__deprecated__` on it. Creating an
   instance of a subclass warns too.
4. With `category=None` nothing is emitted at run time; `__deprecated__` is still set.
5. Annotate the function decorator with a `ParamSpec`, written in the 3.12 syntax:
   `def decorate[**P, R](func: Callable[P, R]) -> Callable[P, R]`.

`api.py` uses your decorator on `fetch_user` (replaced by `get_user`) and on `LegacyClient`
(replaced by `Client`); it is done, and the tests call it.
