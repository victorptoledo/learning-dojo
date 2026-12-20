# D089 Sidequests follow the track's content

- **Status:** accepted
- **Date:** 2026-12-19
- **Area:** content
- **Supersedes:** [D030](D030-sidequests-unlock-by-requirements.md), for the number of sidequests per track

## Context

[D030](D030-sidequests-unlock-by-requirements.md) fixed four sidequests per track, one per level. Phases already follow the size of the subject ([D046](D046-variable-phases-with-a-checkpoint-each.md)), so the eight tracks with six phases had a phase that ended in no project. A review on 2026-12-18 also found four tracks where a central block of skills (PostgreSQL operations, web application security, Git team work, a platform with disaster recovery) was practised only in separate katas, never integrated in a project.

## Decision

- Every track has at least one sidequest per phase from P1 on, with increasing difficulty. The number of sidequests follows the number of phases and has no ceiling.
- A track may have extra sidequests when a central block of skills is integrated by no sidequest.
- Levels N1 to N4 say difficulty and the number of stages (3, 4, 4, 5), not a quota: a track may have more than one sidequest of a level.
- Unlocking by requirements stays as in D030: the first requirement is the main track at the sidequest's level or a later phase. A sidequest never repeats a kata or checkpoint of its own track ([D083](D083-sidequests-never-repeat-a-kata.md)).

## Consequences

- The validator no longer refuses two sidequests of one level in a track. It warns when a phase from P1 on has no sidequest whose first requirement is that phase.
- Eight tracks gain a sidequest for their uncovered phase (cpp, datastructures-and-algorithms, go, java, prompt-engineering, python, rust, typescript) and four gain one for a central block (postgresql, cyber-security, git, devops). The total is counted per track instead of 120.

## Alternatives considered

- Keep four per track: leaves phases without a project.
- One per phase without extras: leaves central blocks without integration.
- A free number with no rule: hard to check.
