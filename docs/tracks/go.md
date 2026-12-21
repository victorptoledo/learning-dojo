# Go

Go 1.27 as it is written today: modules and the toolchain, slices and maps inside, interfaces, errors, generics and iterators, testing and fuzzing, goroutines, channels, the memory model and context, files and io, JSON and CSV, time and zones, net/http, log/slog, pprof and Go in production.

- **Id:** `go` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 32 nodes (19 lessons, 8 katas, 5 checkpoints), 10,100 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-go` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/go/`](../../content/tracks/go/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Install Go 1.27, understand modules and the go command, and meet the dojo's Go katas | 1 | 1 | none |
| P1 Fundamentals | Types and zero values, slices and maps inside, structs and methods, and errors as values | 3 | 1 | 300 XP |
| P2 Intermediate | Interfaces and embedding, generics and iterators, and testing with table tests, fuzzing and benchmarks | 3 | 1 | 350 XP |
| P3 Advanced | Goroutines, channels and select, sync and the memory model, the race detector and context | 4 | 2 | 400 XP |
| P4 The Standard Library | Files, io and bufio, encoding with JSON and CSV, and time with zones and daylight saving: the packages every Go service and tool leans on | 4 | 2 | 450 XP |
| P5 Mastery | HTTP services, structured logging, profiling and Go in production | 4 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Gopher Beginner |
| Yellow Belt | 300 | Slice Header Reader |
| Green Belt | 800 | Error Wrapper |
| Purple Belt | 1500 | Interface Hacker |
| Brown Belt | 2500 | Channel Piper |
| Black Belt | 5000 | Race-Free Architect |
| Sensei | 9000 | Cloud Native Gopher |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Unit converter | 3 | `go:P1` | dojo-go |
| N2 | Backup CLI | 4 | `go:P2, linux:P1, git:P1` | dojo-go |
| N3 | Calendar sync | 4 | `go:P4` | dojo-go |
| N3 | Reverse proxy with rate limiting (portfolio) | 4 | `go:P3, api-design:P1` | dojo-go |
| N4 | Job scheduler | 5 | `go:P5, system-design:P2` | dojo-go |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D076** Six phases: a new The Standard Library phase.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
