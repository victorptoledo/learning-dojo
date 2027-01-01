# Backend Developer

The backend role from the ground up: HTTP, API design, SQL, authentication, caching, messaging, reliability, security, scale and architecture, practised in Java (Spring Boot), Python (FastAPI), TypeScript (Node.js), C# (ASP.NET Core) or Go. Take the track of your language first.

- **Id:** `backend` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 31 nodes (17 lessons, 10 katas, 4 checkpoints), 9,150 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-dotnet`, `dojo-go`, `dojo-java`, `dojo-node`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/backend/`](../../content/tracks/backend/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What the role does, the life of a request and a first HTTP kata | 1 | 1 | none |
| P1 Fundamentals | HTTP, API design, SQL modelling and authentication | 4 | 2 | 300 XP |
| P2 Intermediate | Transactions, caching, messaging, reliable APIs and GraphQL | 4 | 3 | 350 XP |
| P3 Advanced | Scalability, API security, resilience and SRE | 4 | 2 | 400 XP |
| P4 Mastery | System architecture, delivery, web servers, reverse proxies and twelve-factor apps, and engineering leadership | 4 | 2 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | CRUD Developer |
| Yellow Belt | 300 | API Craftsman |
| Green Belt | 800 | Database Tuner |
| Purple Belt | 1500 | Reliability Guardian |
| Brown Belt | 2500 | High Concurrency Specialist |
| Black Belt | 4000 | Principal Backend Engineer |
| Sensei | 6600 | Backend Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Login sessions | 3 | `backend:P1` | dojo-java |
| N2 | Catalogue cache | 4 | `backend:P2` | dojo-java |
| N3 | Overload protection | 4 | `backend:P3` | dojo-java |
| N4 | URL shortener in production (portfolio) | 5 | `backend:P4, go:P2, docker:P2, kubernetes:P2` | dojo-docker, dojo-go, dojo-k8s |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D020** Java, Spring Boot and Backend tracks; Java 25, Spring Boot 4, katas on `dojo-java` (runner side in [D020](../adr/D020-java-runner-image.md)).
- **D056** Checkpoints 3 and 4 without new phases: a hardened statements API and checkout leaving the monolith.
- **D079** Every kata and checkpoint comes in five languages ([ADR](../adr/D079-katas-in-several-languages.md)).
- **D081** The URL shortener in production is Backend N4, across three images (Go service, Docker image, Kubernetes manifests).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
