# Backup Job: Archives, Checksums, Retention and a Lock

The lesson ended with a rule: a backup you have never restored is a hope, not a backup. Write the
script that the nightly timer runs, with the properties that make it trustworthy: nothing that
looks finished until it is, a checksum to verify before a restore, a retention rule that never
touches other files, and a lock so a slow run and the next one never overlap. Press **Enter** to
create the kata folder and open it.

What it practises from this phase: scheduled jobs that are safe to run twice (`flock`), backups
you can verify, exit codes a scheduler and a monitoring check can read, and from earlier phases
`tar`, `sha256sum`, globbing, `getopts` and file descriptors.
