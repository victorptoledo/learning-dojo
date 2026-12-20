# D046 Variable phases, with a checkpoint in every phase

- **Status:** accepted
- **Date:** 2026-11-23
- **Area:** method

## Context

Tracks had fixed phases P0 to P4 and checkpoints only in P1 and P2: there was no final exam, and the template was too narrow for some subjects.

## Decision

1. Each track declares phases `p0` to `pN`, as many as the subject needs. P0 (first steps) has no checkpoint.
2. Every phase from P1 on ends with a checkpoint ([D016](D016-checkpoint-quiz-and-integration-kata.md)). The last one is the track's **final exam**: its quiz covers the advanced phases and its kata is a small integration project. A missing checkpoint is a warning in a `draft` track and an error in a `reviewed` one.
3. Checkpoint XP: 300 in P1, plus 50 per phase.
4. Placement banks and cut-offs exist for every phase.
5. `track:P<n>` in sidequests and careers means "checkpoint of phase n completed".
6. 3 to 7 nodes per phase, checkpoint included (the engine allows 2 to 8).
7. Belts stay XP-based; a track that gains phases revises its thresholds so the last belt comes after the final exam.

Suggested progression: P0 First steps → P1 Fundamentals → P2 Intermediate → P3…Pn-1 Advanced (one phase per large block) → Pn Mastery (final exam).

## Consequences

- Every phase is proven. All 30 tracks were migrated by 2026-11-26; each track's phase choices are in [docs/tracks](../tracks/README.md).

## Alternatives considered

- One final exam per track: cheaper, but intermediate phases go unproven. Keep two checkpoints: advanced phases never tested. Use sidequests as exams: they are optional. Keep P0–P4 fixed: contradicts phases by subject.
