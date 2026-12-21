# Spring Boot

Spring Boot 4 on Java 25: dependency injection, REST APIs, validation, JPA, testing, security and production. Take the Java track first.

- **Id:** `spring-boot` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 29 nodes (17 lessons, 8 katas, 4 checkpoints), 8,300 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-java` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/spring-boot/`](../../content/tracks/spring-boot/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What Spring Boot does, a first project and a first endpoint | 1 | 1 | none |
| P1 Fundamentals | Beans and injection, configuration, REST controllers, validation and errors | 4 | 2 | 300 XP |
| P2 Intermediate | Spring Data JPA, transactions, testing slices and HTTP clients | 4 | 1 | 350 XP |
| P3 Advanced | Spring Security, observability, events, async work and caching | 4 | 2 | 400 XP |
| P4 Mastery | Running Boot in production, native images and application architecture | 4 | 2 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Bean Counter |
| Yellow Belt | 300 | Controller Crafter |
| Green Belt | 800 | Validation Guard |
| Purple Belt | 1500 | Repository Ranger |
| Brown Belt | 2500 | Security Sentinel |
| Black Belt | 4000 | Production Pilot |
| Sensei | 6500 | Spring Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Room booking API | 3 | `spring-boot:P1` | dojo-java |
| N2 | Wallet with transfers | 4 | `spring-boot:P2, sql:P1` | dojo-java |
| N3 | Secure API | 4 | `spring-boot:P3, cyber-security:P1` | dojo-java |
| N4 | Ticket sales without overbooking (portfolio) | 5 | `spring-boot:P4, sql:P3` | dojo-java |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D020** Java, Spring Boot and Backend tracks; Java 25, Spring Boot 4, katas on `dojo-java` (runner side in [D020](../adr/D020-java-runner-image.md)).
- **D034** Spring Boot sidequests: four themes and load tests over real HTTP.
- **D053** Checkpoints 3 and 4 without new phases: an FX desk and invoices going to production.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
