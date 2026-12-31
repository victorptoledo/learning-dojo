# A Deploy Bot With Few Keys

Practice for *Lock Down a Namespace*. Two small jobs in the namespace `shop`.

**1. `bot.yaml`.** The CI pipeline runs as the ServiceAccount `deploy-bot`, which is bound to `cluster-admin` today. All it
does is change the image of Deployments and wait for the rollout.

| Rule |
| --- |
| the ServiceAccount `deploy-bot` stays, in `shop` |
| a **Role** `deploy-bot` in `shop` allows `get`, `list`, `watch` and `patch` on Deployments (API group `apps`), and nothing else |
| a **RoleBinding** `deploy-bot` in `shop` gives that Role to the ServiceAccount |
| the ClusterRoleBinding is gone |

**2. `cache-netpol.yaml`.** Any Pod of the cluster can read the shop's cache today.

| Rule |
| --- |
| a NetworkPolicy `cache` in `shop` selects the Pods with `app.kubernetes.io/name: cache` |
| for `Ingress` only: the Pods with `app.kubernetes.io/name: cart` **of the same namespace** may connect, on TCP `6379` |

A `podSelector` alone in `from` means "Pods of this policy's namespace". As soon as a policy selects a Pod for ingress,
everything the policy does not list is refused, so you need no separate deny rule here.

On a cluster:

```powershell
kubectl auth can-i patch deployments -n shop --as=system:serviceaccount:shop:deploy-bot   # yes
kubectl auth can-i delete deployments -n shop --as=system:serviceaccount:shop:deploy-bot  # no
```

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
