A scanner that cries wolf gets turned off. This stage adds one more rule and three ways to
keep the noise down.

## The `generic-secret` rule

`api_key`, `apikey`, `api-key`, `secret`, `token`, `access_key` or `access-key` (any case, as
the start of a word: `SECRET_KEY` and `tokenValue` count), then `=` or `:`, then a quoted value
of at least 20 characters from `A-Z a-z 0-9 + / = _ -`. Plenty of such values are not secrets
(`"aaaaaaaaaaaaaaaaaaaaaaaa"`, `"user_user_user_user_user"`), so it reports a value only when its
**Shannon entropy is at least 3.5 bits per character**:

```text
H = - Σ p(c) · log2 p(c)    over the distinct characters c, p(c) = count(c) / len(value)
```

## Less noise

- **Placeholders:** a secret of any rule that contains `example`, `changeme`, `xxxx` or `dummy`
  (any case) is not reported. AWS's own documentation key ends in `EXAMPLE`.
- **Inline allow:** a line that contains `secretscan: allow` (in a comment, usually) reports
  nothing.
- **Ignore file:** a folder given as `PATH` may hold a `.secretscan-ignore`: one glob pattern
  per line, matched against each file's path relative to that folder (`fnmatch` rules: `*`
  also crosses `/`); blank lines and lines starting with `#` are skipped. Matching files are
  not read. The ignore file itself is never scanned.

Everything from stage 1 stays as it was.

> [!TIP]
> `collections.Counter(value)` gives the counts; `fnmatch.fnmatchcase` keeps the patterns
> case-sensitive on every system.
