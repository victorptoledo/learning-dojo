# DORA Report

Implement `four_keys(deployments, start, end)` in `dora.py`. Each `Deployment` (already defined)
has:

- `deployed_at`: when it reached production;
- `commit_times`: when each commit it shipped was made (may be empty, for a redeploy);
- `failed`: whether it caused a failure in production that needed a fix;
- `restored_at`: when service was restored after that failure, or `None` if it was not yet.

Only deployments with `start <= deployed_at < end` count. `end <= start` raises `ValueError`.
Return a `Report` (already defined) with:

| Field | Value |
| :--- | :--- |
| `deployments` | how many deployments are in the window |
| `per_week` | `deployments` divided by the window length in weeks (a 14-day window with 6 deployments is `3.0`) |
| `lead_time_hours` | the **median**, over every commit of every deployment in the window, of `deployed_at - commit_time`, in hours; `None` if there is no commit |
| `change_failure_rate` | failed deployments divided by `deployments`, between 0 and 1; `None` if there is no deployment |
| `time_to_restore_hours` | the **median** of `restored_at - deployed_at`, in hours, over failed deployments that were restored; `None` if there is none |
| `unresolved_failures` | failed deployments in the window with `restored_at` set to `None` |

Do not round: the tests compare with a small tolerance. Use the standard library only
(`statistics.median` and `timedelta` arithmetic are enough). All datetimes are naive and in UTC.

The example from the lesson, a 4-week month with 12 deployments, 2 failed and restored in
40 minutes and 3 hours, gives `per_week == 3.0`, `change_failure_rate == 2 / 12` and
`time_to_restore_hours` of about 1.83 (1 h 50 min).
