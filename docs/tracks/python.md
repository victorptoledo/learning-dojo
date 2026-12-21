# Python

Python 3.15 as it is written today: uv, the data model, type hints and protocols, dataclasses, generators, decorators, pytest, asyncio and the GIL, performance, the standard library for files, text and time, and Python in production.

- **Id:** `python` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 32 nodes (20 lessons, 7 katas, 5 checkpoints), 7,800 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/python/`](../../content/tracks/python/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Install Python 3.15 with uv, run a first program and meet the dojo's pytest katas | 1 | 1 | none |
| P1 Fundamentals | The data model, collections, functions, classes, dataclasses and type hints | 5 | 2 | 300 XP |
| P2 Intermediate | Errors, packaging, generators, decorators, context managers and testing with pytest | 5 | 1 | 350 XP |
| P3 Advanced | asyncio and the GIL, protocols and the deeper data model, performance and profiling | 3 | 1 | 400 XP |
| P4 The Standard Library at Work | Files, paths and encodings, text with regular expressions and Unicode, and dates and times with zoneinfo | 3 | 1 | 450 XP |
| P5 Mastery | CPython internals, typed web services and Python in production | 3 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Script Novice |
| Yellow Belt | 300 | List Comprehension Wizard |
| Green Belt | 800 | Type-Hinted Craftsman |
| Purple Belt | 1500 | Generator Whisperer |
| Brown Belt | 2500 | Asyncio Tamer |
| Black Belt | 4500 | Batteries-Included Engineer |
| Sensei | 7500 | Pythonic Grandmaster |

## Versions

5 version folders under `versions/`, oldest first. The phases teach the newest release; each folder covers what its release added and how to move on from it ([D091](../adr/D091-version-folders-in-language-tracks.md)).

| Version | Id | Support | Released | Supported until | Nodes |
|---|---|---|---|---|---|
| Python 3.11 | `py311` | supported | 2022-10 | 2027-10 | 4 |
| Python 3.12 | `py312` | supported | 2023-10 | 2028-10 | 4 |
| Python 3.13 | `py313` | supported | 2024-10 | 2029-10 | 4 |
| Python 3.14 | `py314` | supported | 2025-10 | 2030-10 | 4 |
| Python 3.15 | `py315` | supported | 2026-10 | 2031-10 | 2 |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Downloads organizer | 3 | `python:P1` | dojo-python |
| N2 | Async feed reader | 4 | `python:P2` | dojo-python |
| N3 | Task API | 4 | `python:P3, sql:P1` | dojo-python |
| N4 | Feature flag service (portfolio) | 5 | `python:P5` | dojo-python |
| N4 | The slow pipeline made fast | 5 | `python:P4` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D068** Six phases: a new The Standard Library at Work phase.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
