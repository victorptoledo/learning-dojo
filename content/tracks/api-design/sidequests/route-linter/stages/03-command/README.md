Add `LintCommand` with `public static int run(String[] args, PrintStream out, PrintStream err)`
(and a `main` that exits with it), and a public `RULES`: a `Map<String, String>` from each
of the 16 rule ids to its default severity.

| Severity | Rules |
|---|---|
| `error` | `syntax`, `no-verbs`, `duplicate-route`, `success`, `get-status`, `post-create`, `delete-status`, `not-found`, `problem-details` |
| `warning` | `trailing-slash`, `file-extension`, `kebab-case`, `plural-collections`, `param-name`, `nesting`, `pagination` |

```text
lint FILE [--strict]
```

- Prints each finding as `FILE:LINE: SEVERITY: RULE: MESSAGE` (`FILE` as given), in the order
  `lint` returns them, then a last line `N errors, M warnings`.
- A `.apilint` file in the same folder as `FILE` changes severities: one `off RULE`,
  `warning RULE` or `error RULE` per line, `#` comments and blank lines allowed. `off` hides a
  rule's findings (they are not counted). A line of another shape is
  `error: .apilint line N: expected 'off|warning|error RULE'`, an unknown rule
  `error: .apilint line N: unknown rule 'X'`, both on `stderr` with exit `2`.
- Exit `1` when there is any error, or with `--strict` any warning; `0` otherwise. Wrong
  arguments or a file that cannot be read: a message on `stderr` and `2`.

> [!TIP]
> Start from a copy of `RULES` and let the config overwrite it: the defaults stay in one
> place.
