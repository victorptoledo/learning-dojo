**`burn_rate(slo, store, end, minutes)`** is how many times faster than allowed the budget was spent in a window: the bad share divided by
`slo.allowed`. With nothing in the window it is `None`, not 0: no traffic is no proof of health.

**`alerts(slo, store, now)`** checks three pairs of windows that end at `now`:

| Long | Short | Budget spent in the long window | Action |
| --- | --- | --- | --- |
| 1 hour | 5 minutes | 2% | `page` |
| 6 hours | 30 minutes | 5% | `page` |
| 3 days | 6 hours | 10% | `ticket` |

Calculate the limit from the budget share, since 14.4 is only right for 30 days: `share × window of the SLO ÷ long window`. An alert holds if:

- the burn rate is **above** the limit in both windows; and
- there are at least `slo.min_bad` bad events (or slices) in the long window.

It returns a list of dicts in the order of the table:

```python
{"slo": "checkout", "action": "page", "owner": "team-payments", "window": 60, "burn_rate": 21.6, "limit": 14.4}
```

`burn_rate` is that of the long window. Both numbers are rounded to 2 decimals, **after** comparing.

> [!TIP]
> With an objective of 99.9% and 30 requests an hour, one failure is a burn rate of 33. `min_bad` is what stands between that failure and somebody's
> sleep. It cannot make you notice that the service is completely dead at night: for that you need a probe that sends its own requests.
