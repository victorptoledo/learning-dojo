# Backup Job

Write `backup.sh`, the script a systemd timer or a cron job runs every night:

```text
backup.sh -s SRC -d DEST [-n NAME] [-k KEEP]
backup.sh verify ARCHIVE
```

## Making a backup

| Option | Meaning | Default |
| --- | --- | --- |
| `-s SRC` | the directory to back up (required) | |
| `-d DEST` | the directory that keeps the backups (required; create it if missing) | |
| `-n NAME` | the prefix of this job's files | `backup` |
| `-k KEEP` | how many archives of this job to keep | `7` |

One run:

1. **Locks** `DEST/.NAME.lock` with `flock`, without waiting. If another run holds it, prints
   `backup: already running` to stderr and exits **75** (the "try again later" code that systemd
   and monitoring understand), touching nothing.
2. Writes the archive `DEST/NAME-STAMP.tar.gz` with the **contents** of `SRC` (paths relative to
   `SRC`, so `tar -tzf` lists `./app.conf`, not `/srv/app/app.conf`). `STAMP` is the UTC time
   as `YYYYmmddTHHMMSSZ`, for example `20261218T020000Z`; when the variable `BACKUP_TIME` is
   set, it is used as the stamp instead (the tests set it).
3. Writes `DEST/NAME-STAMP.tar.gz.sha256`, in the format of `sha256sum` with the bare file
   name, so that `cd DEST && sha256sum -c NAME-STAMP.tar.gz.sha256` succeeds.
4. Is **atomic**: until the archive and its checksum are complete and verified, nothing in
   `DEST` has the final name. A temporary file must not be left behind, even on failure.
5. Keeps the newest `KEEP` archives of `NAME` and removes the older ones **with** their
   `.sha256`. Files that are not `NAME-*.tar.gz` or their checksums (another job's backups, a
   README) are never touched.
6. Prints one line: `backup: created DEST/NAME-STAMP.tar.gz (pruned N)` and exits 0.

Errors go to stderr and exit **1**: `backup: no such directory: SRC` when `SRC` is missing, or
`backup: archive already exists: FILE` when a backup with the same stamp exists (do not
overwrite it). A missing `-s` or `-d`, or a `KEEP` that is not a whole number of at least 1,
prints a usage line and exits **2**.

## Verifying a backup

`backup.sh verify ARCHIVE` checks the archive against its `.sha256` and that `tar` can read
it. It prints `backup: ok ARCHIVE` and exits 0, or `backup: checksum mismatch: ARCHIVE` (also
when the `.sha256` is missing) or `backup: unreadable archive: ARCHIVE` on stderr and exits 1.

## Try it

```bash
bash backup.sh -s /etc -d /tmp/backups -n etc -k 3
bash backup.sh verify /tmp/backups/etc-*.tar.gz
flock /tmp/backups/.etc.lock sleep 30 & bash backup.sh -s /etc -d /tmp/backups -n etc; echo $?
```

There are 13 tests: 1 in `tests/visible.bats`, 11 hidden ones and ShellCheck.
