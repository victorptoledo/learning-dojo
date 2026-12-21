# Design Patterns

Design principles first (SOLID, composition, coupling and cohesion), then the Gang of Four patterns that still matter, written in modern Java where records, sealed types and lambdas replace or simplify many of them, then application patterns (repository, unit of work, dependency injection, specification, ports and adapters) and code smells with their refactorings. Most katas are refactorings of messy code, one builds a spreadsheet engine from its public API, and all are graded on behaviour and structure in Java, Python, TypeScript, C# or Go.

- **Id:** `design-patterns` · **Archetype:** `concept` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 28 nodes (15 lessons, 9 katas, 4 checkpoints), 7,150 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-dotnet`, `dojo-go`, `dojo-java`, `dojo-node`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/design-patterns/`](../../content/tracks/design-patterns/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What patterns are and are not, SOLID without slogans, and a first refactoring kata | 2 | 1 | none |
| P1 Fundamentals | Composition, coupling and cohesion, then Strategy, Factory, Adapter, Decorator, Proxy and Facade | 3 | 2 | 350 XP |
| P2 Intermediate | Creational patterns, Observer, Command and Chain of Responsibility, State, Visitor and Composite with sealed types, then Bridge, Flyweight, Mediator, Memento, Iterator and Interpreter in a spreadsheet engine | 4 | 3 | 350 XP |
| P3 Advanced | Application patterns: repository and unit of work, dependency injection, specification, ports and adapters with an anti-corruption layer | 4 | 2 | 400 XP |
| P4 Mastery | Code smells, anti-patterns and refactoring legacy code, and choosing (or removing) a pattern | 2 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Singleton Abuser |
| Yellow Belt | 300 | Factory Practitioner |
| Green Belt | 800 | Strategy Implementer |
| Purple Belt | 1500 | Observer & Event Master |
| Brown Belt | 2500 | Composite & Decorator Pro |
| Black Belt | 4000 | Pattern Discerning Architect |
| Sensei | 6000 | GoF Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Thumbnail service | 3 | `design-patterns:P1` | dojo-java |
| N2 | Document tree | 4 | `design-patterns:P2` | dojo-java |
| N3 | Library loans | 4 | `design-patterns:P3` | dojo-java |
| N4 | Smell radar (portfolio) | 5 | `design-patterns:P4` | dojo-java |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D079** Pilot of katas in five languages: all 12 katas and checkpoints ([ADR](../adr/D079-katas-in-several-languages.md)).
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
