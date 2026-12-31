# System Design

Design systems that scale and survive failure: requirements and estimates, DNS and CDNs, load balancing and consistent hashing, storage engines, caching, overload control, replication and sharding, consistency, messaging, consensus and resilience at scale. Building blocks are practised as katas in Java, Python, TypeScript, C# or Go.

- **Id:** `system-design` · **Archetype:** `concept` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 27 nodes (14 lessons, 9 katas, 4 checkpoints), 7,750 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-dotnet`, `dojo-go`, `dojo-java`, `dojo-node`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/system-design/`](../../content/tracks/system-design/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What system design is, how to frame a problem and estimate it, and a first kata | 1 | 1 | none |
| P1 Fundamentals | DNS and CDNs, load balancing, consistent hashing, storage engines and Bloom filters | 3 | 2 | 350 XP |
| P2 Intermediate | Caching, overload control and back-pressure, and designs for read-heavy systems | 3 | 2 | 350 XP |
| P3 Advanced | Replication, partitioning and rebalancing, consistency models and quorums, and messaging | 3 | 2 | 400 XP |
| P4 Mastery | Consensus and leases, resilience at scale, and designing a system end to end | 4 | 2 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Monolith Builder |
| Yellow Belt | 300 | Cache Master |
| Green Belt | 800 | Sharding Specialist |
| Purple Belt | 1500 | Message Queue Wrangler |
| Brown Belt | 2500 | High Availability Guru |
| Black Belt | 4000 | Distributed Systems Titan |
| Sensei | 7000 | Staff+ Infrastructure Architect |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | URL shortener | 3 | `system-design:P1` | dojo-java |
| N2 | Sharded cache with live resharding | 4 | `system-design:P2` | dojo-java |
| N3 | Event broker (portfolio) | 4 | `system-design:P3` | dojo-java |
| N4 | Replicated log with Raft | 5 | `system-design:P4` | dojo-java |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D042** System Design sidequests: four themes with deterministic tests.
- **D048** Checkpoints 3 and 4 without new phases: an epoch-based failover store and a cell router.
- **D079** Every kata and checkpoint comes in five languages ([ADR](../adr/D079-katas-in-several-languages.md)).

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
