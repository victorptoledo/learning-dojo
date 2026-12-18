# Pod Anatomy

`pod.yaml` holds three objects: the Namespace `billing`, the Secret `smtp-credentials` (both
done) and the Pod `invoice-renderer`, which has gaps and one container in the wrong place.

| Rule | Where |
| --- | --- |
| every namespaced object lives in the namespace `billing` | all |
| the Pod is labelled `app.kubernetes.io/name: invoice-renderer` and `app.kubernetes.io/part-of: billing` | Pod |
| an init container `wait-for-db` (image `busybox:1.37`) that runs **first** and loops until `nc -z postgres.billing.svc.cluster.local 5432` succeeds | Pod |
| a **native sidecar** `log-shipper` (image `fluent/fluent-bit:4.0.3`): an init container with `restartPolicy: Always`, declared after `wait-for-db`, that mounts the volume `logs` at `/var/log/app` **read-only** | Pod |
| the app container `renderer` (image `ghcr.io/acme/invoice-renderer:2.4.1`) mounts `logs` at `/var/log/app` read-write | Pod |
| `logs` is an `emptyDir` volume | Pod |
| the Secret `smtp-credentials` is a volume `smtp` with `defaultMode: 0400`, mounted read-only at `/etc/smtp` in `renderer` (files, not environment variables) | Pod |
| `renderer` gets the environment variable `POD_NAMESPACE` from the downward API (`metadata.namespace`) | Pod |
| the Pod is in the **Guaranteed** QoS class: every container, init and sidecar included, has CPU and memory requests equal to its limits | Pod |
| Kubernetes waits **45** seconds after SIGTERM before it kills the containers | Pod |

On a cluster (the image is fictional, so `renderer` will not start, and `wait-for-db` waits for a
`postgres` Service that you would create; the objects are all accepted):

```powershell
kubectl apply -f pod.yaml
kubectl get pod invoice-renderer -n billing -o jsonpath='{.status.qosClass}'
kubectl describe pod invoice-renderer -n billing
```

There are 13 tests: 1 in `tests/visible.bats`, 11 hidden ones and the kubeconform validation.
