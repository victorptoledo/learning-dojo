A backup nobody restored is a hope, not a backup. Each service's production configuration has
its recovery policy under `dr`: `rpo_minutes` (how much data it may lose), `rto_minutes` (how
long a restore may take), `restore_test_days` (how often a restore must be proven) and
`primary_region`.

The backup store `BACKUPS` holds `catalog.json`, an array of copies
`{service, file, taken_at, region, immutable, sha256}` (the copies of one backup share its
`taken_at`), the archives in `files/`, and `restores.json`, the restore tests on record
`{service, file, tested_at, ok, seconds}` (an empty list when missing). Times are UTC ISO 8601.
"Now" is `$PLATFORM_NOW` (seconds since the epoch) when set, so the tests can fix it.

`platform.sh dr status BACKUPS` prints `SERVICE: ok` or `SERVICE: PROBLEMS` for every service
(`config/services/NAME.yaml`), sorted by name, with these problems in this order, and exits 1 if
any service has one:

| Problem | When |
| --- | --- |
| `rpo` | no backup, or the newest is older than the RPO |
| `no-copy` | no copy of the newest backup outside the primary region |
| `mutable` | no immutable copy of the newest backup |
| `untested` | no successful restore within `restore_test_days` (failed ones do not count) |
| `rto` | the newest successful restore took longer than the RTO |

`platform.sh dr drill SERVICE BACKUPS` proves the newest backup of the primary region (none:
exit 2): the file exists, its SHA-256 is the catalog's, it extracts (`tar -xzf`, into a
temporary folder you remove) and holds a non-empty `dump.sql`. Append the test to
`restores.json` either way, with `tested_at` now and the seconds it took; failures are the
records most worth keeping. Print `drill SERVICE: restored FILE in Ns`, or on stderr
`drill SERVICE: FAILED, REASON` and exit 1, with the reason `the backup file is missing`,
`checksum mismatch`, `the archive does not extract` or `no dump.sql in the backup`.
