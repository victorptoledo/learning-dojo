# Safety Net

Practice for *Checkpoint 2*. Write three small tools in `safety.py`.

**`fallback(value, *, on=Exception)`** is a decorator with arguments. The decorated function
returns `value` when it raises an exception that matches `on` (a class or a tuple of classes).
Any other exception propagates. The function keeps its `__name__` and `__doc__`.

```python
@fallback(0, on=ValueError)
def to_int(text): return int(text)

to_int("7"), to_int("seven")    # (7, 0)
```

**`override(settings, key, value)`** is a context manager. Inside the block
`settings[key]` is `value`; when the block ends, **also when it raises**, the old value is
back, or the key is gone if it was not there before. Exceptions propagate. `as` gives the
settings.

```python
settings = {"debug": False}
with override(settings, "debug", True):
    ...                          # settings["debug"] is True
settings                         # {"debug": False}
```

**`read_port(settings) -> int`** returns `settings["port"]` as an `int`. When the key is missing
or its text is not a number, it raises `SettingsError` (already written) **chained** to the
original `KeyError` or `ValueError`, so `error.__cause__` is that error.

Tools: `functools.wraps`, `contextlib.contextmanager` with `try`/`finally`, a sentinel object,
`raise ... from error`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
