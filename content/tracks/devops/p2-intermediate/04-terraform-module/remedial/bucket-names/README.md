# Bucket Names by Rule

Practice for *A Terraform Module with Guard Rails*. A tiny module that creates nothing: it computes the names of a team's
storage buckets, so that everybody writes them in the same way. `versions.tf` is done.

**`variables.tf`**

| Variable | Type | Default | Rejected when |
| --- | --- | --- | --- |
| `team` | `string` | none | it is not 2 to 12 lower-case letters |
| `buckets` | `map(number)` (purpose → days to keep) | none | the map is empty, or a value is below 1 |

**`outputs.tf`**

| Output | Value |
| --- | --- |
| `names` | a map from each purpose to `acme-<team>-<purpose>` |
| `short_lived` | the sorted list of the purposes that are kept for 7 days or less |

For `team = "search"` and `buckets = { logs = 7, index = 90 }`, `names` is
`{ index = "acme-search-index", logs = "acme-search-logs" }` and `short_lived` is `["logs"]`.

Pieces: `can(regex("^...$", var.team))`, `alltrue([for days in var.buckets : ...])`,
`{ for purpose, days in var.buckets : purpose => ... }`, and a `for` with an `if` at its end.

The dojo runs `terraform fmt -check`, `validate` and `terraform test`, all offline.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
