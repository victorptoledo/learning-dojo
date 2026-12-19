Write the `flags` command in `flagship/cli.py` with `argparse`:
`main(argv: list[str] | None = None) -> int` reads `sys.argv[1:]` when `argv` is `None`
and **returns** the exit code (it never calls `sys.exit`).

```text
flags check FILE
flags eval FILE KEY [--user USER] [--attr NAME=VALUE]... [--json]
```

| Case | stdout | stderr | exit |
| --- | --- | --- | --- |
| `check`, no problems | `ok: 2 flags` (`1 flag`) | | 0 |
| `check`, problems | | one line per problem, `FILE: <problem>` | 1 |
| `eval` | `on (rule 1)`: the variant and the reason | | 0 |
| `eval --json` | `{"key": ..., "variant": ..., "value": ..., "reason": ...}` | | 0 |
| `eval` of a file with problems | | a line that says to run `flags check` | 2 |
| `eval` of an unknown key | | `error: no flag 'nope'` | 2 |
| a file that cannot be read (missing, not UTF-8) | | `error: cannot read FILE` | 2 |
| a usage error (no command, missing arguments, an `--attr` without `=`) | | `flags: <message>` | 2 |

An `--attr` value made only of digits, with an optional `-`, is an `int`; anything else stays a
string. `--user` is always a string. Errors go to stderr so that scripts can read stdout.

argparse calls `sys.exit(2)` on a usage error: override `ArgumentParser.error` in a subclass to
raise an exception of your own instead (subparsers use the same class). Tests call `main` with
pytest's `capsys`.
