"It looked right on the five tickets I tried" is not an evaluation. Add a labelled dataset and
the numbers.

## `load_dataset(path) -> list[tuple[str, str]]`

A JSON Lines file, one `{"text": "...", "label": "..."}` per line; blank lines are skipped.
It raises `DatasetError` (with the list in `.problems`) listing
every bad line:

- `line N: not JSON`
- `line N: needs "text" and "label"` (missing, or not strings, or not an object)
- `line N: unknown label 'X'`
- `the dataset is empty` when there are no rows and no other problem.

## `evaluate(dataset, classifier) -> dict`

Classifies every row and returns:

```python
{
    "total": 12,
    "accuracy": 0.75,          # right answers / total
    "needs_human": 0.083,      # FALLBACK answers / total
    "labels": {                # every label, in LABELS order
        "billing": {"precision": 0.667, "recall": 1.0, "f1": 0.8, "support": 2},
        ...
    },
    "confusion": {             # expected label -> predicted label -> count
        "billing": {"billing": 2, "bug": 0, "account": 0, "other": 0, "needs_human": 0},
        ...
    },
}
```

- `precision` of a label: right answers of that label / answers of that label (a `FALLBACK`
  is nobody's answer); `recall`: right answers / rows that have that label (`support`);
  `f1`: `2 * p * r / (p + r)` computed from the **rounded** `p` and `r`.
- Every ratio is rounded to 3 decimals; a ratio over zero is `0.0`.
- The classifier's cache applies: duplicated tickets call the model once.

> [!TIP]
> Fill the confusion matrix first; every other number is a sum over it.
