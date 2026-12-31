# Two Reports

Practice for *Checkpoint 2*. `base/` has a CronJob `report` that runs every night. Two teams want their own copy:
write both overlays without touching `base/`.

| Rule | `overlays/sales` | `overlays/support` |
| --- | --- | --- |
| namespace | `sales` | `support` |
| every object name starts with | `sales-` | `support-` |
| schedule (a patch) | `0 7 * * 1` (Mondays, 7:00) | not changed |
| image tag of `ghcr.io/acme/report` | `1.5.0` | not changed |
| `suspend` (a patch) | not changed | `true` |

The fields of `kustomization.yaml` you need: `resources`, `namespace`, `namePrefix`, `images`, `patches`. A patch names its
target and only what changes:

```yaml
patches:
  - patch: |
      apiVersion: batch/v1
      kind: CronJob
      metadata: { name: report }     # the name in the base, without the prefix
      spec: { ... }
```

The dojo renders both with `kustomize build overlays/<team>`. On your machine: `kubectl kustomize overlays/sales`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
