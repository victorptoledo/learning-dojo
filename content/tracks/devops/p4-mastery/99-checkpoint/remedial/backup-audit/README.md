# The Backup Audit

Practice for *Checkpoint 4*. Every service promised a recovery point. Who keeps the promise? Write
`audit.sh BACKUPS`. The file has one service per line, with fields separated by spaces. Lines that are empty or start with
`#` are skipped:

```text
# service  tier      minutes-since-backup  days-since-restore-test
orders     critical  12                    20
search     standard  2000                  15
```

| Tier | A backup is late after | A restore test is late after |
| --- | --- | --- |
| `critical` | more than 15 minutes | more than 30 days |
| `standard` | more than 1440 minutes | more than 90 days |

For each problem print one line, in the order of the file; for one service, the backup comes before the test:

```text
search: backup is 2000 minutes old, limit 1440
search: restore test is 95 days old, limit 90
search: never tested a restore
```

- `never` in the last column means that nobody has ever restored that backup: use the third message.
- An unknown tier stops nothing: print `NAME: unknown tier 'TIER'` and go on.
- At the end always print `audit: N services, M problems`.
- Exit **0** without problems and **1** with any, so a scheduled job can fail. Without exactly one argument, print
  `usage: audit.sh BACKUPS` on stderr and exit 2.

Why does the restore test count as much as the backup? A backup nobody has restored is only a hope.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
