# A Newsletter Resource

Practice for *Checkpoint 4*. The marketing team wants to write `kubectl get newsletters`. The CRD in `crd/newsletters.yaml`
accepts anything today. Give it a schema and let readers see the objects.

**`crd/newsletters.yaml`** (one version, `v1`)

| Rule |
| --- |
| `spec` is required, and so are its fields `topic` and `frequency` |
| `topic` is a string; `frequency` is one of `daily`, `weekly`, `monthly` |
| `maxItems` is optional: an integer from 1 to 50 |
| any other field of `spec` is refused; `status` is an object that keeps any field |
| the **status subresource** is on |
| `kubectl get` prints two more columns: `Frequency` (`.spec.frequency`, `string`) and `Age` (`.metadata.creationTimestamp`, `date`) |

**`viewer.yaml`**

| Rule |
| --- |
| a ClusterRole `newsletters-view` with `get`, `list` and `watch` on `newsletters` of the group `marketing.acme.io` |
| the label `rbac.authorization.k8s.io/aggregate-to-view: "true"`, so that everyone with the built-in role `view` gets it |

A field that the schema does not name is unknown. `x-kubernetes-preserve-unknown-fields: true` turns that check off for one
object, so leave it on `status` only. `subresources` and `additionalPrinterColumns` go next to `schema`, in the version.

The dojo has no cluster: the tests read your schema and check sample objects against it, as the API server would.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
