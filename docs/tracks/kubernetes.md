# Kubernetes

Containers at scale, declared and reconciled: the control plane, Pods, Deployments, Services, configuration, probes and resources, scheduling, storage and StatefulSets, Ingress and the Gateway API, Jobs, Kustomize and Helm, RBAC, Pod security, NetworkPolicy, autoscaling, debugging, operators and production operation.

- **Id:** `kubernetes` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 28 nodes (18 lessons, 6 katas, 4 checkpoints), 7,200 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-k8s` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/kubernetes/`](../../content/tracks/kubernetes/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Why Kubernetes exists, a local cluster with kubectl and a first Pod manifest | 1 | 1 | none |
| P1 Fundamentals | The control plane, Pods, Deployments and rollouts, Services and DNS, configuration, probes and resources | 6 | 1 | 300 XP |
| P2 Intermediate | Scheduling, storage and StatefulSets, Ingress and the Gateway API, Jobs and CronJobs, Kustomize and Helm | 5 | 1 | 400 XP |
| P3 Advanced | RBAC, Pod security, NetworkPolicy, autoscaling and safe releases with Helm | 3 | 2 | 450 XP |
| P4 Mastery | Debugging, operators and CRDs, and running clusters in production | 3 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | kubectl Applier |
| Yellow Belt | 300 | Pod Navigator |
| Green Belt | 800 | Helm Packager |
| Purple Belt | 1500 | Traffic & Ingress Controller |
| Brown Belt | 2500 | Auto-scaling Architect |
| Black Belt | 5000 | Cluster Operator |
| Sensei | 7000 | Kubernetes Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Notice board on Kubernetes | 3 | `kubernetes:P1` | dojo-k8s |
| N2 | Invoices in every environment | 4 | `kubernetes:P2` | dojo-k8s |
| N3 | A Helm chart for the status page | 4 | `kubernetes:P3` | dojo-k8s |
| N4 | Storefront in production | 5 | `kubernetes:P4` | dojo-k8s |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D041** Kubernetes sidequests: four themes, tested without a cluster.
- **D066** Checkpoints 3 and 4 without new phases: a thumbnail worker in Helm and a Database operator.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
