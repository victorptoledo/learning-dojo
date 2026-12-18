Write `BurnRate(slo)` for an availability SLO such as `0.999` (strictly between 0 and 1, else
`IllegalArgumentException`). Time is in whole minutes.

| Method | Does |
| --- | --- |
| `record(minute, total, errors)` | adds a minute's counts (several records for one minute add up); errors outside 0..total is an `IllegalArgumentException` |
| `burnRate(now, windowMinutes)` | over the minutes in `(now − window, now]`: `(errors / total) / (1 − slo)`, 2 decimals; 0 without traffic |
| `alerts(now)` | for each rule of `RULES` in order whose long **and** short window both burn at or above its threshold: `"<severity>: <long>m/<short>m at <threshold>x"` |
| `budgetRemaining(now)` | over the last `BUDGET_WINDOW` (30 days): `1 − errors / (total × (1 − slo))`, 3 decimals, negative once overspent; 1 without traffic |

The rules (given) are the SRE workbook's: page at 14.4× over 1 h and 5 min (2% of a 30-day
budget in an hour), page at 6× over 6 h and 30 min, ticket at 1× over 3 days and 6 h.

> [!NOTE]
> The short window is what stops an alert soon after the problem ends; the long one keeps a
> brief spike from paging anyone at 3 AM.
