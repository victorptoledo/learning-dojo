Write `secretscan.py` with `main(argv: list[str]) -> int`, which returns the exit code:

```text
python secretscan.py scan PATH...
```

Each `PATH` is a file or a folder; folders are walked recursively, skipping `.git` folders.
A file with a NUL byte in its first 8192 bytes is binary and is skipped. Text is read as
UTF-8, and bytes that are not UTF-8 must not crash the scan.

## Rules

| Rule | Finds |
|---|---|
| `aws-access-key-id` | `AKIA` or `ASIA` followed by 16 capital letters or digits, as a whole word |
| `github-token` | `ghp_`, `gho_`, `ghu_`, `ghs_` or `ghr_` followed by 36 letters or digits, as a whole word |
| `private-key` | a `-----BEGIN PRIVATE KEY-----` header, also with `RSA `, `EC `, `DSA ` or `OPENSSH ` before `PRIVATE` (public keys and certificates are fine) |
| `password-assignment` | `password`, `passwd` or `pwd` (any case, as a word), then `=` or `:`, then a quoted value of at least 8 characters with no spaces or quotes |

## Output

One line per finding on `stdout`, sorted by path, then line number, then rule:

```text
src/settings.py:12:password-assignment:s3cr***
```

The path is the `PATH` you were given, joined with the file's path inside it when it is a
folder (with `/`). The last field is the **first 4 characters of the secret followed by
`***`**: a scanner that prints the secret in a CI log has just leaked it again. A line with
two secrets gives two findings.

On `stderr` it prints `N secrets found`. The exit code is `0` when nothing was found, `1` when
something was, and `2` for a usage error (no `scan`, no path) or a path that does not exist,
with a message on `stderr`.

> [!TIP]
> One compiled regular expression per rule, with a named group for the secret part, keeps
> the redaction in one place. `\b` gives the "whole word" rule.
