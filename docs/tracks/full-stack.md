# Full Stack Developer

The end-to-end slice of a product: browser and server talking over HTTP, typed contracts, data modelling to UI, authentication across the stack, caching, deployment, observability and a full feature from database to page, practised in TypeScript on Node.js, Spring Boot, SQL and Compose. Take TypeScript, SQL and Backend Developer alongside or before it.

- **Id:** `full-stack` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 28 nodes (16 lessons, 8 katas, 4 checkpoints), 8,000 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-devops`, `dojo-docker`, `dojo-java`, `dojo-node`, `dojo-sql` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/full-stack/`](../../content/tracks/full-stack/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What the role does, the web platform and a first page talking to a server | 2 | 1 | none |
| P1 Fundamentals | HTTP between browser and server, typed contracts, data modelling and rendering UI | 4 | 2 | 350 XP |
| P2 Intermediate | Authentication across the stack, data fetching and caching, rendering strategies and a full feature | 3 | 2 | 400 XP |
| P3 Advanced | Deploying the stack, observability end to end, performance and real-time | 3 | 2 | 450 XP |
| P4 Mastery | Architecture choices, testing strategy and production ownership | 4 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Page Builder |
| Yellow Belt | 300 | REST Connector |
| Green Belt | 800 | Fullstack Integrator |
| Purple Belt | 1500 | Session Keeper |
| Brown Belt | 2500 | Production Shipper |
| Black Belt | 5000 | End-to-End Architect |
| Sensei | 7000 | Fullstack Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Link page | 3 | `full-stack:P1` | dojo-node, dojo-web |
| N2 | Pre-rendered blog | 4 | `full-stack:P2` | dojo-node |
| N3 | Dashboard back end | 4 | `full-stack:P3` | dojo-node |
| N4 | Release train | 5 | `full-stack:P4` | dojo-node |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D062** Checkpoints 3 and 4 without new phases: a live order tracker and splitting a name field without downtime.
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
