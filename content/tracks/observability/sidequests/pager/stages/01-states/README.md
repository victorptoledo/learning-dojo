A rule is a dict: `{"name": "HighErrors", "for": 120, "keep_firing_for": 0, "labels": {"severity": "critical"}}`. The last
three are optional; times are in seconds and default to 0.

`Evaluator(rules)` remembers its alerts from one evaluation to the next. `evaluate(results, now)` gets, for each rule name,
the list of label sets for which the condition is true now, such as `{"HighErrors": [{"route": "/pay"}]}`. A rule that is
missing has none. It returns a list of alerts, sorted by their labels:

```python
{"labels": {"alertname": "HighErrors", "route": "/pay", "severity": "critical"}, "state": "firing", "since": 1200}
```

- **Labels:** those of the series, plus those of the rule, which win, plus `alertname`.
- **Pending:** the condition is true, but not yet for `for` seconds. `since` is when it became true. If it stops being
  true, the alert disappears without a trace.
- **Firing:** the condition has been true for at least `for` seconds, at once if `for` is 0. `since` is the evaluation in
  which it began to fire.
- **Resolved:** the condition of a firing alert is no longer true. It is returned **once** in this state, with `since` as
  that moment, and then forgotten. If the condition comes back later, it is a new alert that starts as pending.
- **`keep_firing_for`:** a firing alert stays firing until its condition has been missing for that long, counted from the
  first evaluation without it. If the condition returns in the meantime, that count starts again the next time.

> [!NOTE]
> `keep_firing_for` is for conditions that flap: without it, one good minute in the middle of an incident produces a
> "resolved" and then a new page.
