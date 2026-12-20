`platform.sh scan` looks for three kinds of problems in the repository, the checks a pipeline
runs before anything ships:

| Rule | Severity | Where | Location |
| --- | --- | --- | --- |
| `image-unpinned` | high | every `image:` in `deploy/*.yaml` (any depth, every YAML document) not pinned by `@sha256:` and 64 hex digits | `deploy/FILE.yaml` |
| `plain-secret` | critical | in every `config/**/*.yaml` except `schema.yaml`, a string under a key ending in `password`, `secret`, `token` or `api_key` (`api-key`, `apikey`; any case) that is not a `${secret:...}` reference | `FILE:dotted.path` |
| `vulnerable-dependency` | from the advisory | each `name==version` line of `deps.lock` (`#` comments allowed) affected by an advisory of `advisories.json`: `introduced <= version < fixed`, compared as versions (`2.10.0` is after `2.2.2`); no `fixed` means no fix yet | `deps.lock:NAME` |

Messages: `IMAGE is not pinned by digest`; `a secret value is written in the repository` (never
the value); `NAME VERSION is affected by ID, fixed in VERSION` or `..., no fix yet`.

Print one line per finding, `SEVERITY RULE LOCATION: MESSAGE`, sorted by severity (critical
first), then location, rule and message. `--json` prints the same findings as a JSON array of
objects with `severity`, `rule`, `location` and `message` (`[]` when clean).

Exit 1 when a finding is at or above `--fail-on` (`low`, `medium`, `high` or `critical`; `high`
by default), 0 otherwise. An unknown option or level exits 2. A repository without `deploy/`,
`deps.lock` or `advisories.json` just has nothing of that kind to report.
