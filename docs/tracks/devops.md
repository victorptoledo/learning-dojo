# DevOps & Cloud

The DevOps role from commit to production and back: delivery metrics, Linux and containers for operations, CI pipelines, configuration management, Kubernetes, continuous delivery and GitOps, Terraform, release strategies, observability, SLOs and burn-rate alerts, DevSecOps, cloud networking and cost, incident response, platform engineering and disaster recovery. It composes the Linux, Git, Docker and Kubernetes tracks; take them for depth.

- **Id:** `devops` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 30 nodes (18 lessons, 8 katas, 4 checkpoints), 8,500 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-devops`, `dojo-k8s`, `dojo-linux`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/devops/`](../../content/tracks/devops/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What the role does, DORA metrics and a first CI workflow | 2 | 2 | none |
| P1 Fundamentals | Linux and containers for operations, CI pipelines and idempotent configuration management | 4 | 1 | 350 XP |
| P2 Intermediate | Kubernetes, continuous delivery and GitOps, Terraform and safe release strategies | 4 | 2 | 450 XP |
| P3 Advanced | Observability, SLOs and burn-rate alerts, DevSecOps, cloud networking and cost | 4 | 2 | 500 XP |
| P4 Mastery | Incident response, platform engineering and disaster recovery | 4 | 1 | 550 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Bash Apprentice |
| Yellow Belt | 300 | Container Sailor |
| Green Belt | 800 | CI/CD Automator |
| Purple Belt | 1500 | Kubernetes Pilot |
| Brown Belt | 2500 | Terraform Architect |
| Black Belt | 5000 | Site Reliability Engineer (SRE) |
| Sensei | 7500 | Infrastructure Commander |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | CI for a script toolbox | 3 | `devops:P1, git:P1` | dojo-devops |
| N2 | Reproducible releases | 4 | `devops:P2` | dojo-devops |
| N3 | SLOs as code (portfolio) | 4 | `devops:P3` | dojo-devops |
| N3 | The internal platform | 4 | `devops:P4` | dojo-devops |
| N4 | Canary controller | 5 | `devops:P4, kubernetes:P2` | dojo-devops |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D044** DevOps sidequests: four themes, tested with fake tools.
- **D065** Checkpoints 3 and 4 without new phases: payments API readiness and a golden path.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
