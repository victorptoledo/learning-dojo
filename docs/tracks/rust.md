# Rust

Master the systems language without fearing the borrow checker and without a garbage collector.

- **Id:** `rust` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 34 nodes (20 lessons, 9 katas, 5 checkpoints), 9,450 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-rust` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/rust/`](../../content/tracks/rust/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Install the toolchain, run a first program and see why the language exists | 1 | 1 | none |
| P1 Fundamentals | Types, syntax, control flow, functions and basic data structures | 5 | 2 | 300 XP |
| P2 Intermediate | Abstractions, error handling, data manipulation and good practices | 4 | 2 | 350 XP |
| P3 Advanced | Performance, concurrency, design patterns and architecture | 3 | 1 | 400 XP |
| P4 Traits, Macros and Unsafe | Make your own types feel built in, write code that writes code, and build safe APIs over unsafe code and C | 3 | 1 | 450 XP |
| P5 Mastery | Async from the runtime up, production scenarios and resilience | 4 | 2 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Java Refugee |
| Yellow Belt | 300 | Borrow Apprentice |
| Green Belt | 800 | Pattern Matcher |
| Purple Belt | 1500 | Trait Master |
| Brown Belt | 2500 | Pointer Alchemist |
| Black Belt | 5000 | Fearless Concurrency Master |
| Sensei | 8000 | Ferris Ascended |

## Versions

2 version folders under `versions/`, oldest first. The phases teach the newest release; each folder covers what its release added and how to move on from it ([D091](../adr/D091-version-folders-in-language-tracks.md)).

| Version | Id | Support | Released | Supported until | Nodes |
|---|---|---|---|---|---|
| Rust 2021 | `edition2021` | edition | 2021-10 | - | 4 |
| Rust 2024 | `edition2024` | edition | 2025-02 | - | 2 |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Terminal calculator | 3 | `rust:P1` | dojo-rust |
| N2 | File indexer | 4 | `rust:P2` | dojo-rust |
| N3 | LRU cache with metrics | 3 | `rust:P3, devops:P1` | dojo-devops, dojo-rust |
| N3 | Safe bindings to a C ring buffer | 4 | `rust:P4` | dojo-rust |
| N4 | TCP key-value server (portfolio) | 5 | `rust:P5, linux:P1` | dojo-rust |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D029** Pilot of practice katas: one per kata and checkpoint ([ADR](../adr/D029-practice-katas-on-request.md)).
- **D077** Six phases: a new Traits, Macros and Unsafe phase.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
