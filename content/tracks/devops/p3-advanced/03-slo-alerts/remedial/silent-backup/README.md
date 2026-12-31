# The Silent Backup

Practice for *SLO Alerts*. A failed request makes noise. A backup job that stopped running makes none. After every good
backup the job writes the time to the gauge `backup_last_success_timestamp_seconds` (seconds since 1970), with the label
`job="db-backup"`. It runs once a day. Write `backup.rules.yml`.

**A recording rule** in the group `backup-recordings`:

| Record | Value |
| --- | --- |
| `job:backup_age_seconds:max` | `time()` minus the timestamp of `job="db-backup"`, the largest one per `job` |

**Two alerts** in the group `backup-alerts`:

| Alert | Fires when | `for` | `severity` | `summary` |
| --- | --- | --- | --- | --- |
| `BackupTooOld` | the recorded age is above **26 hours** (one day plus two hours to spare) | `10m` | `page` | `the last good backup is more than 26 hours old` |
| `BackupMetricMissing` | the metric with `job="db-backup"` does not exist at all | `30m` | `ticket` | `the backup job reports nothing` |

The second alert is the one people forget. When the metric disappears, the first expression has no value, and no value is
not "above 26 hours": it never fires. `absent(...)` returns 1 exactly when there is nothing.

The dojo runs `promtool check rules` and hidden `promtool test rules` files. In them, time starts at 0.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
