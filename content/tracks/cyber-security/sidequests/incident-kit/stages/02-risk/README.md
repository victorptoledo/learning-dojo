Rank risks and hold fixes to deadlines.

| Name | Does |
| --- | --- |
| `risk(likelihood, impact)` | `(score, rating)`: score is the product of two values from 1 to 5 (else `ValueError`); 20 and up is `critical`, 10 and up `high`, 5 and up `medium`, below that `low` |
| `residual(score, effectiveness)` | the score left after a control that removes a fraction (0 to 1, else `ValueError`) of it, rounded |
| `SLA_DAYS` | days to fix by severity: critical 7, high 30, medium 90, low 180 |
| `due_date(found, severity)` | `found` (a `date`) plus the SLA |
| `overdue(findings, today)` | `(id, days late)` for each unfixed finding past its due date, most late first, then by id |
| `mean_time_to_remediate(findings)` | per severity, the mean of days from `found` to `fixed` over the fixed findings, 1 decimal; severities with none fixed are left out |

A **finding** is `{"id", "severity", "found", "fixed"}` with dates, `fixed` being `None` while
open.

> [!TIP]
> Mean time to remediate per severity is the number a security program reports upward: it shows
> whether critical issues really move faster than the rest.
