# The Nightly Cleaner

Practice for *Checkpoint 3*. The chart `cleaner` deletes finished preview Pods every night. It works, as root and with the
default account. Finish the templates; `values.yaml` is complete.

| Rule | Where |
| --- | --- |
| the CronJob's Pods use the ServiceAccount named like the release (given) | `cronjob.yaml` |
| they meet the **restricted** profile as UID `10001`: `runAsNonRoot`, seccomp `RuntimeDefault`, `allowPrivilegeEscalation: false`, all capabilities dropped | `cronjob.yaml` |
| the root file system is read-only | `cronjob.yaml` |
| when `rbac.create`: a **Role** named like the release that allows only `list` and `delete` on Pods, and a **RoleBinding** with the same name that gives it to the ServiceAccount in the release namespace | `rbac.yaml` |

The Pod template of a CronJob is deep: `spec.jobTemplate.spec.template.spec`. `runAsUser`, `runAsNonRoot` and
`seccompProfile` can go on the Pod; the other fields exist only on the container.

The dojo renders the release `cleaner` in the namespace `preview`, and once more without RBAC:

```text
default:  helm template cleaner chart --namespace preview
norbac:   helm template cleaner chart --namespace preview --set rbac.create=false
```

In a template, the release namespace is `{{ .Release.Namespace }}`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
