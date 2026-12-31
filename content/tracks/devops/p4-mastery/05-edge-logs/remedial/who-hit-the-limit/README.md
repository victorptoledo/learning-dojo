# Who Hit the Limit?

Practice for *Edge Logs*. The proxy answers `429` when a client sends too many requests. Support asks which clients were
refused, and whether they are real customers or a script. The log is already in JSON, one object per line:

```text
{"client":"198.51.100.7","path":"/search","status":429,"ua":"curl/8.9"}
```

Write `limited.sh [FILE]` (it reads stdin without a file). For every client with at least one `429`, print one line:

```text
198.51.100.7 refused 3 of 4 (75%) top /search
```

| Part | Value |
| --- | --- |
| `refused A of B` | its `429` answers, and all its requests |
| `(P%)` | the share, rounded to a whole number |
| `top PATH` | the path with the most `429` answers for this client; on a tie, the first one in alphabetical order |

- The most refused client comes first. On a tie, sort by the client address as text.
- Clients without a `429` are not printed. If nobody was refused, print nothing. The exit code is always 0.

One `jq -s -r` program is enough: `group_by(.client)`, `map(select(...)) | length`, `sort_by(-.refused, .client)`,
`round`. ShellCheck also reads the script.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
