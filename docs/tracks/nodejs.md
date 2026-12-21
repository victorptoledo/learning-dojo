# Node.js

Node.js 26 backends written in TypeScript: V8 and libuv, the event loop, modules and npm, events, the file system, streams and backpressure, HTTP servers, errors and testing, worker threads, child processes, security, graceful shutdown, AsyncLocalStorage and performance.

- **Id:** `nodejs` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 29 nodes (17 lessons, 8 katas, 4 checkpoints), 5,850 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-node` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/nodejs/`](../../content/tracks/nodejs/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | See what Node.js is, run TypeScript on Node.js 26, use modules and npm, and write a first command-line program | 2 | 1 | none |
| P1 Fundamentals | The event loop, async patterns, events, the file system and processes | 5 | 1 | 300 XP |
| P2 Intermediate | Streams and backpressure, HTTP servers, error handling and testing | 3 | 2 | 350 XP |
| P3 Advanced | Worker threads, child processes and secure Node.js code | 4 | 3 | 400 XP |
| P4 Mastery | Production lifecycle, request context and observability, performance and scaling | 3 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Console Logger |
| Yellow Belt | 300 | Callback Tamer |
| Green Belt | 800 | Async/Await Navigator |
| Purple Belt | 1500 | Stream Piper |
| Brown Belt | 2500 | Event Loop Doctor |
| Black Belt | 4000 | Production Node Architect |
| Sensei | 5000 | Node.js Grandmaster |

## Versions

3 version folders under `versions/`, oldest first. The phases teach the newest release; each folder covers what its release added and how to move on from it ([D091](../adr/D091-version-folders-in-language-tracks.md)).

| Version | Id | Support | Released | Supported until | Nodes |
|---|---|---|---|---|---|
| Node.js 22 | `node22` | lts | 2024-04 | 2027-04 | 4 |
| Node.js 24 | `node24` | lts | 2025-05 | 2028-04 | 4 |
| Node.js 26 | `node26` | lts | 2026-05 | 2029-04 | 2 |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Folder mirror | 3 | `nodejs:P1` | dojo-node |
| N2 | Polls API | 4 | `nodejs:P2, api-design:P1` | dojo-node |
| N3 | Durable job queue | 4 | `nodejs:P3` | dojo-node |
| N4 | Event ingestion service (portfolio) | 5 | `nodejs:P4` | dojo-node |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D032** `dojo-node` links npm workspaces into `node_modules`, so the monorepo sidequest can import packages by name offline.
- **D038** Node.js sidequests: four themes, tested against real resources.
- **D058** Checkpoints 3 and 4 without new phases: a job runner and a catalogue gateway.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
