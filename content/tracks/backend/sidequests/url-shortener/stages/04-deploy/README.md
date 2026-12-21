Write the manifests in `k8s/` (any number of `.yaml` files there). The dojo renders the
folder, validates it with kubeconform against the Kubernetes 1.38 schemas and reads the
objects, with no cluster.

| Object | Contract |
|---|---|
| `Namespace` `links` | every other object lives in it |
| `Deployment` `shortener` | `1` replica with the `Recreate` strategy; one container `shortener` running `registry.example.com/shortener:1.0.0`, port `8080` named `http` |
| | env `DATA_FILE=/data/links.jsonl` and `BASE_URL=https://sho.rt`, and nothing else |
| | `readinessProbe` and `livenessProbe`: `httpGet` on `/healthz`, port `http` |
| | CPU and memory requests, a memory limit |
| | `runAsNonRoot: true` with `runAsUser: 10001` (the image's user), `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, every capability dropped |
| | a volume from the claim `shortener-data`, mounted at `/data`, with `fsGroup: 10001` so the user can write it |
| `PersistentVolumeClaim` `shortener-data` | `ReadWriteOnce`, `1Gi` |
| `Service` `shortener` | port `80` to the target port `http`, selecting the Deployment's Pods |

Why one replica and `Recreate`: the links live in one file on a `ReadWriteOnce` volume, and
only one process may append to it. A `RollingUpdate` would start the new Pod while the old
one still holds the volume, and two writers would corrupt the file. Scaling out needs a
database first, which is what the review prompt asks about.

> [!TIP]
> A read-only root file system is fine here: the only writes go to `/data`, which is the
> volume. With a cluster, `kubectl apply --dry-run=server -f k8s/` checks the same objects.
