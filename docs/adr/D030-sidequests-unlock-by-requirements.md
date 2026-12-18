# D030 Four sidequests per track, unlocked by requirements

- **Status:** accepted
- **Date:** 2026-11-16
- **Area:** content

## Context

Sidequests should unlock when the learner meets their basic requirements, with enough of them per track.

## Decision

- Each sidequest has a main track and may require others. Four per track, one per level (N1 to N4).
- It unlocks by itself when all requirements are met. `track:P<n>` means the checkpoint of phase n is complete. N1 asks for P1 of the main track, up to N4 for P4; other tracks ask for an equal or lower level.
- Skipped nodes count after the Belt Exam. A locked sidequest shows what is missing. A level is not required for the next.

## Consequences

- Unlocking uses checkpoints the engine already evaluates. 120 sidequests at four per track; the status per track is in [docs/tracks](../tracks/README.md).

## Alternatives considered

- Unlock by a skill list: finer, hard to explain. Only cross-track sidequests: too few. Require the previous level: holds back those who know the subject.
