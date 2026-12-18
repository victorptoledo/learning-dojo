# Pod Anatomy: Init Containers, a Sidecar, a Secret and QoS

Phase 1 taught what a Pod is made of. This kata puts the parts together in one Pod, the
`invoice-renderer` of a billing team: it must not start before its database answers, it ships its
logs through a sidecar, it reads SMTP credentials from a Secret and it must be the last Pod the
kubelet evicts when a node runs out of memory. Press **Enter** to create the kata folder, then
complete `pod.yaml`.

What each part practises:

| Part | Lesson |
| --- | --- |
| the `billing` namespace and the recommended labels | Pods: labels and namespaces |
| `wait-for-db` polls `postgres.billing.svc.cluster.local` | Services and cluster DNS |
| `log-shipper`, an init container with `restartPolicy: Always` | Pods: native sidecars |
| the `smtp-credentials` Secret as read-only files, `POD_NAMESPACE` from the downward API | ConfigMaps and Secrets |
| requests equal to limits in every container | Probes, requests and limits, and QoS classes |
