# The Cost Guard

Practice for *Checkpoint 3*. Somebody left eight large test servers on over the holidays. Write a module that computes a
team's monthly bill and rejects a plan that breaks the rules. It creates nothing. `versions.tf` and `prices.tf` are done.

**`variables.tf`**

| Variable | Rejected when |
| --- | --- |
| `environment` (`string`) | it is not `dev` or `prod` |
| `servers` (`map(object({ size = string, count = number }))`) | a `size` is not a key of `local.prices` |
| | in `dev`, a size is `large` |
| `budget` (`number`, USD per month) | the cost of all servers is above it |

**`outputs.tf`**

| Output | Value |
| --- | --- |
| `monthly_cost` | the sum of price × count over all servers |
| `cost_by_server` | server → price × count |

The prices are in `local.prices`: `small` 15, `medium` 60, `large` 240. A validation may read other variables and locals
(Terraform 1.9 and later). Look up a price with `lookup(local.prices, s.size, 0)`: with an unknown size, the budget rule
should not crash while the size rule explains the mistake.

Pieces: `alltrue([for ... : ...])`, `sum([for ... : ...])` (it fails on an empty list; `concat([0], [...])` helps).

The dojo runs `terraform fmt -check`, `validate` and `terraform test` offline.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
