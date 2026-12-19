Someone scaled orders by hand during an incident and nobody wrote it down. Now production runs
something no file describes. `platform.sh drift SERVICE ENV LIVE.json` compares the rendered
configuration (it must render cleanly, or exit 2) with what the running system reports, a JSON
object (anything else exits 2).

Leaf by leaf, sorted by dotted path:

| Line | When |
| --- | --- |
| `changed PATH: RENDERED -> LIVE` | both have it, with other values (JSON values) |
| `missing PATH (want RENDERED)` | rendered, not live |
| `unexpected PATH` | live, not rendered: no value printed |

Then `SERVICE ENV: N drifted` and exit 1; or `SERVICE ENV: no drift` and exit 0.

Two rules make this safe to run in CI:

- **Secrets.** Where the render holds a `${secret:...}` reference, the live side holds the real
  value. Any value that is there and not empty counts as equal, and **no secret value ever
  reaches the output**. A missing one is `missing PATH`, without a `want`; an empty one is a change.
- **Keys the system manages.** `config/drift-ignore.txt` lists path prefixes, one per line
  (`#` comments and empty lines are skipped), such as `status.`: paths that start with one are
  not drift. Without the file, nothing is ignored.
