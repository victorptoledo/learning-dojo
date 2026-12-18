# D083 A sidequest never repeats an existing kata

- **Status:** accepted
- **Date:** 2026-11-29
- **Area:** content

## Context

When the sidequest plan was written, several themes repeated katas or checkpoints that already existed.

## Decision

- Before a sidequest is written, its theme is checked against the track's katas and checkpoints. A theme that repeats one is swapped for something from the same phase that the track does not yet exercise in code.
- Tracks with no sidequest get an N1 before any track gets an N2.
- The themes chosen per track are listed in [docs/tracks](../tracks/README.md) (this rule was applied again in D084).

## Consequences

- Every sidequest adds practice. All 30 tracks have at least one sidequest.

## Alternatives considered

- Follow the plan literally: repeats work. Finish all four of a track first: leaves others empty longer.
