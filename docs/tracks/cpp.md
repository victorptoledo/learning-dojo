# C++

C++23 on GCC 16 as it is written today: the build model and CMake, values and references, containers and algorithms, classes, RAII and smart pointers, move semantics, exceptions and std::expected, templates and concepts, ranges and generators, threads and the memory model, polymorphism, std::format and std::from_chars, files and std::filesystem, std::chrono time zones, performance, compile-time code and C++ in production.

- **Id:** `cpp` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 33 nodes (19 lessons, 9 katas, 5 checkpoints), 10,150 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-cpp` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/cpp/`](../../content/tracks/cpp/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Understand the build model, compile and link a first program with CMake, and meet the dojo's C++ katas | 1 | 1 | none |
| P1 Fundamentals | Types and references, functions and lambdas, standard containers and algorithms, and classes with invariants | 4 | 1 | 300 XP |
| P2 Intermediate | RAII and smart pointers, move semantics, exceptions and std::expected, and templates with concepts | 4 | 2 | 400 XP |
| P3 Advanced | Ranges and generators, threads and the memory model, and polymorphism with virtual functions, variants and type erasure | 4 | 3 | 450 XP |
| P4 Files, Time and Text | Formatting and parsing text with std::format and std::from_chars, files and directories with streams and std::filesystem, and time with std::chrono clocks, calendars and time zones | 3 | 1 | 500 XP |
| P5 Mastery | Performance and profiling, compile-time programming, and C++ in production | 3 | 1 | 550 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Raw Pointer Novice |
| Yellow Belt | 300 | RAII Practitioner |
| Green Belt | 800 | Move Semantics Fighter |
| Purple Belt | 1500 | Template Metaprogrammer |
| Brown Belt | 2500 | Zero-Cost Optimizer |
| Black Belt | 5000 | Systems Core Master |
| Sensei | 9000 | C++ Grandmaster |

## Versions

3 version folders under `versions/`, oldest first. The phases teach the newest release; each folder covers what its release added and how to move on from it ([D091](../adr/D091-version-folders-in-language-tracks.md)).

| Version | Id | Support | Released | Supported until | Nodes |
|---|---|---|---|---|---|
| C++20 | `cpp20` | standard | 2020-12 | - | 4 |
| C++23 | `cpp23` | standard | 2024-10 | - | 2 |
| C++26 | `cpp26` | standard | 2026-03 | - | 2 |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Matrix calculator | 3 | `cpp:P1` | dojo-cpp |
| N2 | INI config reader | 4 | `cpp:P2` | dojo-cpp |
| N3 | Expression interpreter | 4 | `cpp:P3` | dojo-cpp |
| N4 | Log converter | 5 | `cpp:P5` | dojo-cpp |
| N4 | Minimal HTTP server (portfolio) | 5 | `cpp:P4, linux:P2, computer-science:P2` | dojo-cpp |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D073** Six phases: a new Files, Time and Text phase.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
