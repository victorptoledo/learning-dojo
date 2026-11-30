A new prompt or a new model version should not ship when it makes things worse. Add a gate
against a saved baseline, and the command CI runs.

## `gate(report, baseline, max_accuracy_drop=0.02, max_recall_drop=0.05) -> list[str]`

Both arguments are reports from `evaluate`. The problems, in this order:

- `accuracy fell from 0.900 to 0.850` when the accuracy dropped by **more** than
  `max_accuracy_drop`;
- `recall of 'bug' fell from 0.800 to 0.700` for each label (in `LABELS` order) whose recall
  dropped by more than `max_recall_drop`: a better average can hide a label that broke;
- `needs_human rose from 0.000 to 0.100` when the fallback share rose by more than
  `max_recall_drop`.

Numbers are printed with 3 decimals. A drop exactly equal to the limit passes, and
improvements never fail.

## `main(argv, model) -> int`

```text
tickets.py eval DATA --baseline FILE [--update-baseline]
```

`model` is passed in (the tests give a fake; your own entry point would build a real client).
It loads `DATA`, evaluates a fresh `Classifier(model)` and prints one summary line on
`stdout`: `accuracy 0.750 on 8 tickets, needs_human 0.125`. Then:

| Case | Does | Exit |
|---|---|---|
| `--update-baseline` | writes the report as JSON to `FILE` (creating or replacing it) | `0` |
| no baseline file | `error: no baseline at FILE: ...` on `stderr` | `2` |
| `gate` finds problems | each as `regression: PROBLEM` on `stderr` | `1` |
| no problems | nothing more | `0` |
| bad arguments, a missing `DATA`, or a `DatasetError` (each problem as `error: PROBLEM`) | message on `stderr` | `2` |

> [!TIP]
> Compare with a small tolerance (`1e-9`) so that `0.900 - 0.880` is not "more than 0.02"
> because of floating point.
