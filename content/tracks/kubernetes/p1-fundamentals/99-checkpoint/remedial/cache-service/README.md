# A Cache Behind a Service

Practice for *Checkpoint 1*. Other Pods should reach a Valkey cache at `cache:6379`. Write its two objects in
`cache.yaml`:

| Rule | Object |
| --- | --- |
| a Deployment `cache` with **1** replica; its Pods carry the label `app.kubernetes.io/name: cache`, and the selector matches it | Deployment |
| the strategy is `Recreate`: two caches must never run side by side | Deployment |
| one container `valkey`, image `valkey/valkey:8.1`, port `6379` named `valkey` | Deployment |
| readiness **and** liveness probes that open a TCP connection to the port named `valkey` | Deployment |
| requests `cpu: 50m`, `memory: 64Mi`; a memory limit of `128Mi` | Deployment |
| a Service `cache` on port `6379` that selects those Pods and targets the port **by name** | Service |

The cache does not speak HTTP, so the probes use `tcpSocket: { port: ... }` instead of `httpGet`.

The label is written three times: in the selector of the Deployment, in the Pod template and in the selector of the
Service. If the last one is wrong, nothing fails to apply. The Service just has no endpoints.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
