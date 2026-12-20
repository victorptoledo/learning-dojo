# Slim CI

A dbt-style project describes its models in a **manifest**. CI compares the pull request's
manifest with production's to decide what to build, what to read from production instead, and
whether the change breaks a contract. Write the four functions in `slimci.py` (standard library
only).

A manifest is a `dict` from model name to:

```python
{"checksum": "d1", "depends_on": ["int_order_totals", "stg_customers"],
 "columns": {"order_id": "int", "amount": "int"}, "contract": True}
```

`depends_on` may name things that are not models (sources such as `raw.orders`): ignore them.
`columns` and `contract` may be missing (`{}` and `False`).

## `modified(prod, pr) -> list[str]`

Models of `pr` that are new or whose checksum differs from production, sorted.

## `build_order(pr, selected) -> list[str]`

The selected models **and every model downstream of them** (children, grandchildren, ...), in an
order where each model comes after the models it depends on. When several models are ready at
the same time, take them alphabetically. A dependency cycle anywhere in `pr` is a `ValueError`.

## `breaking(prod, pr) -> list[str]`

Only models with `"contract": True` **in production** are checked:

- `<model>: model removed` when it is gone from `pr`;
- `<model>: column <c> removed` when a production column is missing;
- `<model>: column <c> changed from <old> to <new>` when its type changed.

Added columns are fine. Sorted.

## `ci_plan(prod, pr) -> dict`

```python
{"build": build_order(pr, modified(prod, pr)),
 "defer": [...],      # models that built models depend on, are in pr and are not built: read from prod
 "breaking": breaking(prod, pr),
 "ok": True}          # False when anything is breaking
```

`defer` is sorted.

There are 2 tests in `tests/test_visible.py` and 9 hidden ones.
