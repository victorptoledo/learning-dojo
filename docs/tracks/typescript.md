# TypeScript

TypeScript 7 on Node.js 26 as it is written today: strict mode, structural typing, narrowing, generics, type-level programming, ES modules, async code, runtime validation, iterators and async streams, declaration files, testing and TypeScript in production.

- **Id:** `typescript` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 30 nodes (16 lessons, 9 katas, 5 checkpoints), 6,600 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-node` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/typescript/`](../../content/tracks/typescript/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Install TypeScript 7 and Node.js 26, type-check with tsc, run .ts files and meet the dojo's katas | 1 | 1 | none |
| P1 Fundamentals | Structural typing, unions and narrowing, interfaces, functions, classes and generics | 4 | 2 | 300 XP |
| P2 Intermediate | Type-level programming, enums vs unions, satisfies, ES modules, async code and errors | 3 | 2 | 350 XP |
| P3 Advanced | Runtime validation, declaration files, testing and linting, typed APIs with mapped types | 3 | 2 | 400 XP |
| P4 Iteration | Iterators and generators, lazy sequences, async iteration over streams, backpressure and cancellation | 2 | 1 | 450 XP |
| P5 Mastery | Builds and CI, monorepos and project references, soundness and type-checking performance | 3 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Any Abuser |
| Yellow Belt | 300 | Interface Modeler |
| Green Belt | 800 | Generics Craftsman |
| Purple Belt | 1500 | Conditional Types Wizard |
| Brown Belt | 2500 | Type-Level Metaprogrammer |
| Black Belt | 5000 | Sound Architecture Titan |
| Sensei | 6000 | TypeScript Grandmaster |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Form validator | 3 | `typescript:P1` | dojo-node |
| N2 | Typed HTTP client | 4 | `typescript:P2, api-design:P1` | dojo-node |
| N3 | Paged API reader | 4 | `typescript:P4` | dojo-node |
| N3 | Typed state machine | 4 | `typescript:P3` | dojo-node |
| N4 | Monorepo with a shared package (portfolio) | 5 | `typescript:P5, git:P2` | dojo-node |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D032** `dojo-node` links npm workspaces into `node_modules`, so the monorepo sidequest can import packages by name offline.
- **D059** Six phases: a new Iteration phase.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
