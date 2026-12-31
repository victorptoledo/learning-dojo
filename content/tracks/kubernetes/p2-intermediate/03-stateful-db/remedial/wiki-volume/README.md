# One Wiki, One Volume

Practice for *A Database with a StatefulSet*. A team wiki keeps its pages in files. It runs as **one** Pod, so it needs no
StatefulSet: a Deployment and a claim are enough. Today its pages are gone after every restart. Fix `wiki.yaml`:

| Rule | Object |
| --- | --- |
| a PersistentVolumeClaim `wiki-pages`: access mode `ReadWriteOncePod`, `5Gi`, class `standard` | PersistentVolumeClaim |
| the Pod has a volume `pages` that uses that claim, instead of the `emptyDir` | Deployment |
| the container mounts `pages` at `/var/lib/wiki` (it is mounted in the wrong place today) | Deployment |
| the strategy is `Recreate` | Deployment |
| the Pod sets `fsGroup: 2000`, so that the non-root wiki can write to the volume | Deployment |

Why `Recreate`? `ReadWriteOncePod` lets a single Pod use the volume. With a rolling update the new Pod would wait for the
volume while the old one waits for the new one to be ready, and the rollout would never end.

On a cluster:

```powershell
kubectl apply -f wiki.yaml
kubectl get pvc wiki-pages                    # Bound
kubectl delete pod -l app.kubernetes.io/name=wiki   # the pages survive
```

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
