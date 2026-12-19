# Docker & Containers

Containers from the kernel up: images and layers, Dockerfiles, multi-stage builds and caching, volumes and networks, Compose, secrets, hardening, BuildKit, the image supply chain, runtime security, debugging and production operation.

- **Id:** `docker` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 27 nodes (16 lessons, 7 katas, 4 checkpoints), 6,600 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-docker` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/docker/`](../../content/tracks/docker/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Install Docker Desktop, run a first container and build a first image | 1 | 1 | none |
| P1 Fundamentals | What a container is, images and layers, the container lifecycle, Dockerfiles, storage and networking | 6 | 1 | 300 XP |
| P2 Intermediate | Cache-friendly Dockerfiles, multi-stage builds, hardened images and Compose stacks | 4 | 1 | 400 XP |
| P3 Advanced | BuildKit, the image supply chain, secrets and runtime security | 3 | 3 | 400 XP |
| P4 Mastery | Logs and debugging, production operation and the runtime underneath | 2 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Image Puller |
| Yellow Belt | 300 | Dockerfile Crafter |
| Green Belt | 800 | Compose Conductor |
| Purple Belt | 1500 | Layer Optimization Pro |
| Brown Belt | 2500 | Container Security Hardener |
| Black Belt | 4000 | Runtime Virtuoso |
| Sensei | 6500 | Docker Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Guestbook | 3 | `docker:P1` | dojo-docker |
| N2 | Lean URL shortener | 4 | `docker:P2` | dojo-docker |
| N3 | Order stack | 4 | `docker:P3` | dojo-docker |
| N4 | Release image | 5 | `docker:P4` | dojo-docker |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D035** Docker sidequests: four themes and the commands each stage runs.
- **D055** Checkpoints 3 and 4 without new phases: a release build with private dependencies and the catalogue launch day.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
