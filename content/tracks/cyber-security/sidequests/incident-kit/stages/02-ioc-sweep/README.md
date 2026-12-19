Sweep your own artifacts for a shared list of indicators: the first thing to do when a partner or a feed reports a campaign.

| Name | Does |
| --- | --- |
| `refang(text)` | undoes the usual defanging: `hxxp` (any case) → `http`, `[.]`, `(.)`, `{.}` → `.`, `[:]` → `:`, `[at]`, `[@]` → `@` |
| `defang(text)` | `http` at the start → `hxxp`, every `.` → `[.]` |
| `classify(value)` | `sha256` (64 hex), `md5` (32 hex), `cidr` (has a `/` and parses as a network), `ip` (v4 or v6), `url` (`http://` or `https://`), `domain` (labels and a TLD of 2+ letters); anything else is a `ValueError` |
| `load_iocs(lines)` | `{kind: set of values}`: drops `#` comments and blank lines, refangs, lower-cases, classifies |
| `sweep(iocs, artifacts)` | the hits, see below |
| `affected_hosts(hits)` | the sorted distinct hosts |

`artifacts` has lists under `dns` (`query`), `net` (`dst`), `proxy` (`url`) and `files`
(`sha256` and/or `md5`), every row with a `time` and a `host`. A **hit** is `{"ioc", "type",
"artifact", "host", "time"}`:

- a DNS query (any case, trailing `.` ignored) equal to a domain or a subdomain of one
  (`cdn.evil.example` hits `evil.example`; `notevil.example` does not);
- a network destination equal to an IP, or else inside a CIDR (the `ioc` is the network);
- a proxy URL equal to a URL, any case;
- a file hash equal to a hash.

Sort the hits by time, host, then ioc.
