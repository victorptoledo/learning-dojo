# Java

Java 25 as it is written today: records, sealed types, pattern matching, streams, virtual threads and the JVM in production.

- **Id:** `java` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 32 nodes (19 lessons, 8 katas, 5 checkpoints), 9,050 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-java` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/java/`](../../content/tracks/java/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Install JDK 25, run a first program and meet the dojo's Java katas | 1 | 1 | none |
| P1 Fundamentals | Modern syntax, records, sealed types, pattern matching and collections | 4 | 2 | 300 XP |
| P2 Intermediate | Lambdas, generics, streams, errors, builds and tests | 4 | 1 | 350 XP |
| P3 Advanced | Virtual threads, concurrency tools and design patterns in modern Java | 3 | 1 | 400 XP |
| P4 The Java Platform | Files and text I/O, dates and times, and the annotations and reflection that frameworks run on | 4 | 2 | 450 XP |
| P5 Mastery | The JVM under load, native images and Java in production | 3 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Java 8 Legacy |
| Yellow Belt | 300 | Record Keeper |
| Green Belt | 800 | Pattern Matcher |
| Purple Belt | 1500 | Stream Master |
| Brown Belt | 2500 | Virtual Threads Pioneer |
| Black Belt | 5000 | JVM Tuning Specialist |
| Sensei | 8000 | Java Grandmaster |

## Versions

5 version folders under `versions/`, oldest first. The phases teach the newest release; each folder covers what its release added and how to move on from it ([D091](../adr/D091-version-folders-in-language-tracks.md)).

| Version | Id | Support | Released | Supported until | Nodes |
|---|---|---|---|---|---|
| Java 8 | `java8` | lts | 2014-03 | - | 4 |
| Java 11 | `java11` | lts | 2018-09 | - | 4 |
| Java 17 | `java17` | lts | 2021-09 | - | 4 |
| Java 21 | `java21` | lts | 2023-09 | - | 4 |
| Java 25 | `java25` | lts | 2025-09 | - | 2 |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Contacts book | 3 | `java:P1` | dojo-java |
| N2 | Discount engine | 4 | `java:P2` | dojo-java |
| N3 | Resilient task queue | 3 | `java:P3, postgresql:P1, system-design:P1` | dojo-java, dojo-sql |
| N4 | Mini dependency injection | 5 | `java:P4, design-patterns:P1` | dojo-java |
| N4 | Time-series store (portfolio) | 5 | `java:P5` | dojo-java |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D020** Java, Spring Boot and Backend tracks; Java 25, Spring Boot 4, katas on `dojo-java` (runner side in [D020](../adr/D020-java-runner-image.md)).
- **D052** Checkpoints 3 and 4 without new phases. Superseded by D057 ([ADR](../adr/D052-java-checkpoints-3-and-4.md)).
- **D057** Six phases: a new P4 The Java Platform (NIO.2, java.time, annotations and reflection); Mastery becomes P5.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
