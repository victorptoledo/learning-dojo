# Open Ports

Practice for *Checkpoint 3*. Write `exposed.sh SS_FILE SSHD_FILE`. It reads two saved files and prints what to
close.

**Sockets.** `SS_FILE` is the output of `ss -Htln`, without a header:

```text
LISTEN 0 4096      0.0.0.0:22      0.0.0.0:*
LISTEN 0 4096    127.0.0.1:5432    0.0.0.0:*
LISTEN 0 4096         [::]:6379       [::]:*
```

The fourth field is `ADDRESS:PORT`. Addresses `127.*` and `[::1]` are only for the machine itself; every other one is
**public**. For each public port other than `22` and `443` print `close port PORT`, once, in order of the number.

**SSH.** `SSHD_FILE` is a `sshd_config`. Print `ssh allows passwords` unless `PasswordAuthentication` is `no`, then
`ssh allows root` unless `PermitRootLogin` is `no`. For sshd:

- the **first** line of a keyword wins, and later ones are ignored;
- keywords and these values ignore case;
- a line that starts with `#` is a comment, and a keyword without a line has its default, which is not `no`.

The tests use no `Include` and no `Match`.

The sockets come first, then SSH. When there is nothing to report, print `nothing exposed` and exit `0`; otherwise exit
`1`. Not exactly two readable files: `usage: exposed.sh SS_FILE SSHD_FILE` on stderr, exit `2`.

Tools: in awk, `sub(/.*:/, "", port)` keeps the part after the last colon; `sort -nu`; `tolower($1)`; `exit` after
the first match.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
