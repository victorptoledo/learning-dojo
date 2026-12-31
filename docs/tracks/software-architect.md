# Software Architecture

The decisions above the code: quality attributes and trade-offs, decision records, modularity and package dependencies, layered, hexagonal and clean architecture, the modular monolith and microservices, strategic and tactical domain-driven design, event-driven architecture and integration patterns, evolutionary architecture with fitness functions, C4 documentation and the architect's role. The katas are small codebases in Java, Python, TypeScript, C# or Go whose architecture you fix and then guard with fitness functions over the dependencies of the code, ArchUnit-style.

- **Id:** `software-architect` · **Archetype:** `concept` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 27 nodes (15 lessons, 8 katas, 4 checkpoints), 6,200 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-dotnet`, `dojo-go`, `dojo-java`, `dojo-node`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/software-architect/`](../../content/tracks/software-architect/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What architecture is, quality attributes and trade-offs, decision records, and a first fitness function | 2 | 1 | none |
| P1 Fundamentals | Modularity, coupling and cohesion between modules, layers, package cycles, and hexagonal, onion and clean architecture | 3 | 1 | 400 XP |
| P2 Intermediate | The modular monolith and its boundaries, microservices and their costs, and strategic DDD with bounded contexts and context maps | 4 | 3 | 400 XP |
| P3 Advanced | Tactical DDD and aggregates, event-driven architecture with CQRS and the outbox, and integration patterns and sagas | 3 | 2 | 400 XP |
| P4 Mastery | Evolutionary architecture and fitness function suites, documenting with C4 and arc42, and the architect's role and governance | 3 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Spaghetti Untangler |
| Yellow Belt | 300 | Decision Recorder |
| Green Belt | 800 | Dependency Rule Keeper |
| Purple Belt | 1500 | Bounded Context Navigator |
| Brown Belt | 2500 | Event-Driven Strategist |
| Black Belt | 4000 | Evolutionary Architect |
| Sensei | 5500 | Trade-off Master |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Dependency analyzer | 3 | `software-architect:P1` | dojo-java |
| N2 | Service split | 4 | `software-architect:P2` | dojo-java |
| N3 | Order events (portfolio) | 4 | `software-architect:P3` | dojo-java |
| N4 | Architecture guard | 5 | `software-architect:P4` | dojo-java |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D050** Checkpoints 3 and 4 without new phases: a travel saga and strangling a pricing engine.
- **D079** Every kata and checkpoint comes in five languages ([ADR](../adr/D079-katas-in-several-languages.md)).
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
