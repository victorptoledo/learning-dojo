# Frozen Settings Without frozendict

This application supports **Python 3.14**: `pyproject.toml` says `requires-python = ">=3.14"`,
and the dojo runs ruff with target-version `py314`, so 3.15 syntax such as
`{**layer for layer in layers}` fails the check. The builtins `frozendict` and `sentinel` (3.15)
are not allowed either. Write `settings.py`:

1. `FrozenMap`, a generic `collections.abc.Mapping`:
   - `FrozenMap({"a": 1})`, `FrozenMap([("a", 1)])` and `FrozenMap(a=1)` all work; it copies its
     input, so changing the original dict later does not change it.
   - `m["x"] = 1`, `del m["x"]` and adding attributes (`m.extra = 1`) raise errors
     (`TypeError` for items, `AttributeError` for attributes).
   - It is hashable when its values are: equal maps (same items, any order) have the same
     hash, so a `FrozenMap` can be a dict key or an argument of a `functools.cache` function.
   - `m | other` returns a new `FrozenMap`, `other`'s values winning; `other` may be any mapping.
   - `repr(FrozenMap(a=1))` is `FrozenMap({'a': 1})`.
2. `merge(*layers)`: a `FrozenMap` of all the layers, later layers winning. No layers gives an
   empty map.
3. `MISSING`, a unique sentinel object, and `require(settings, key, default=MISSING)`: the value
   for `key`; if the key is absent, `default` when one was given (even `None`), otherwise
   `KeyError` with a message naming the key.
