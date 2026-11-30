Two features the next stage needs: a Git hook must scan what is **staged**, which is not on
disk as a file, and a CI job wants findings it can parse.

```text
python secretscan.py scan [--format text|json] PATH...
python secretscan.py scan [--format text|json] --stdin-name NAME
```

- **`--stdin-name NAME`** reads the content from standard input (as bytes: the binary rule of
  stage 1 applies) and reports its findings under `NAME`, as if it were a file with that
  path. `.secretscan-ignore` in the **current folder** applies to `NAME`: a hook runs at the top
  of the repository, where the ignore file lives. Giving paths and `--stdin-name` together, or
  neither, is a usage error (exit `2`).
- **`--format json`** prints one JSON array on `stdout` instead of lines: an object per
  finding with `path`, `line` (a number), `rule` and `secret` (still redacted), in the same
  order. No findings is `[]`. `--format text` is the default. Any other value is exit `2`.
- The options may come in any order and before or after the paths. `stderr` and the exit
  codes stay as they were.

> [!TIP]
> `sys.stdin.buffer.read()` gives the bytes. `json.dumps` of a list of dicts is the whole
> output format.
