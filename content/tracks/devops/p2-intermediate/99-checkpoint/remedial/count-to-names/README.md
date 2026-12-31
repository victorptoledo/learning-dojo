# From Numbers to Names

Practice for *Checkpoint 2*. `main.tf` creates three queues with `count`, so Terraform knows them as `queue[0]`,
`queue[1]` and `queue[2]`. Remove `"orders"` from the start of the list and every queue moves up one place: Terraform
replaces them all. With `for_each`, each one is known by its name.

The configuration is **already applied**. Change `main.tf`:

| Rule | How |
| --- | --- |
| `queues` is a `set(string)` with the same three names | the variable's type |
| one `terraform_data.queue` per name, with the same `input` as today | `for_each = var.queues`, `each.key` |
| the applied queues are kept: nothing is destroyed or created | three `moved` blocks |
| the output `queues` is a map from each name to the resource's `output` | a `for` expression |

```hcl
moved {
  from = terraform_data.queue[0]
  to   = terraform_data.queue["orders"]
}
```

The order in the old list tells you which number each name had.

`terraform_data` is built into Terraform, so the dojo can do the real thing: it applies the old configuration, puts yours
in its place and runs `terraform plan`. The plan must say `0 to add, 0 to change, 0 to destroy`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
