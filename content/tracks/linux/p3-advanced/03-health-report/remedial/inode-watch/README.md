# Inode Watch

Practice for *Health Report*. A disk with free space can still refuse new files when it has no free **inodes**: each
file needs one, however small. Write `inodes.sh [-w LIMIT]`. It reads the output of `df -Pi` from **standard input**:

```text
Filesystem     Inodes  IUsed   IFree IUse% Mounted on
/dev/sda1     1000000 100000  900000   10% /
/dev/sdb1       20000  19000    1000   95% /var/spool/mail
tmpfs          500000      9  499991    1% /run
/dev/sdc1           0      0       0     - /boot/efi
```

- Print one line for each filesystem whose use is **at least** `LIMIT` percent (default `80`):
  `/var/spool/mail 95% (1000 free)`. Most used first; equal use by mount point.
- Skip `tmpfs` and `devtmpfs`, and filesystems without inodes (`Inodes` is 0 and the use is `-`).
- A mount point can contain spaces: it is everything from the sixth field on.
- With such a line exit `1`; with none print `inodes ok` and exit `0`.
- A `LIMIT` that is not a whole number from 1 to 100, an unknown option or any operand: print
  `usage: df -Pi | inodes.sh [-w LIMIT]` on stderr and exit `2`.

On a real system: `df -Pi | bash inodes.sh -w 50`.

Tools: `getopts`, `awk 'NR > 1'`, `$5 + 0` (awk reads `95%` as 95), a loop from field 6 to `NF`,
`sort -t$'\t' -k1,1nr -k2,2`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
