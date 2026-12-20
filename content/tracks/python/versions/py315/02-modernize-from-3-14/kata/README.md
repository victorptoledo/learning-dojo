# Modernize Python 3.14 Code

A sales report tool was written for Python 3.14 and now runs on **3.15**: `pyproject.toml` says
`requires-python = ">=3.15"`. The code in `report.py` is **correct**, and the behaviour tests pass
already. Replace its five 3.14 workarounds with the 3.15 way, **without changing what it does**:

1. `to_json` imports `json` inside the function so that `--help` starts fast. Use
   `lazy import json` at the top of the module instead (PEP 810).
2. `DEFAULTS` is a `MappingProxyType`, which is read-only but cannot be hashed. Make it a
   `frozendict` (PEP 814), and make `options` return a `frozendict` too.
3. `_MISSING = object()` is the default of `option`. Use `MISSING = sentinel("MISSING")`
   (PEP 661).
4. `options` merges its layers with a loop and `update`. Use a dict comprehension with
   unpacking, `{**layer for layer in ...}` (PEP 798).
5. `all_rows` flattens the batches with a nested comprehension. Use `[*batch for batch in ...]`.

The grading tests check the behaviour and, in tests whose names contain `structure`, the source
of `report.py`. One behaviour test fails on the 3.14 code: it uses the options as a cache key,
which works once they are a hashable `frozendict`.
